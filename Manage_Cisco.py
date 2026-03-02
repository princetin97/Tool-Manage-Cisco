import tkinter as tk
from tkinter import scrolledtext, messagebox, font, filedialog
import paramiko
import threading
import time
import csv
import os
import datetime
from netmiko import ConnectHandler

class CiscoConfiguratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Cisco Switch Configuration Tool")
        self.root.geometry("950x780")

        # -- Font Styles --
        self.default_font = font.Font(family="Arial", size=10)
        self.bold_font = font.Font(family="Arial", size=10, weight="bold")
        self.title_font = font.Font(family="Arial", size=12, weight="bold")

        # -- Main Frames --
        self.main_frame = tk.Frame(root, padx=10, pady=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # -- Device Connection Frame --
        self.device_frame = tk.LabelFrame(self.main_frame, text="Thiết Bị Kết Nối", font=self.title_font, padx=10, pady=10)
        self.device_frame.pack(fill=tk.X, pady=(0, 10))

        self.header_frame = tk.Frame(self.device_frame)
        self.header_frame.pack(fill=tk.X, expand=True, pady=(0, 5))

        tk.Label(self.header_frame, text="Địa chỉ IP", font=self.bold_font, width=25).pack(side=tk.LEFT, padx=5)
        tk.Label(self.header_frame, text="Username", font=self.bold_font, width=15).pack(side=tk.LEFT, padx=5)
        tk.Label(self.header_frame, text="Mật khẩu", font=self.bold_font, width=15).pack(side=tk.LEFT, padx=5)

        self.canvas = tk.Canvas(self.device_frame, borderwidth=0, background="#ffffff", height=210)
        self.scrollable_frame = tk.Frame(self.canvas, background="#ffffff")
        self.vsb = tk.Scrollbar(self.device_frame, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vsb.set)

        self.vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.create_window((4,4), window=self.scrollable_frame, anchor="nw", tags="self.scrollable_frame")

        self.scrollable_frame.bind(
            "<Configure>", 
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.device_rows = []
        self.add_device_row()

        # -- Control Buttons for Devices --
        self.device_control_frame = tk.Frame(self.main_frame)
        self.device_control_frame.pack(fill=tk.X, pady=5)
        tk.Button(self.device_control_frame, text="➕ Thêm thiết bị", command=self.add_device_row, font=self.default_font).pack(side=tk.LEFT, padx=5)
        tk.Button(self.device_control_frame, text="🔄 Kết nối đến tất cả thiết bị", command=self.test_all_connections, font=self.default_font).pack(side=tk.LEFT, padx=5)
        tk.Button(self.device_control_frame, text="❌ Xóa tất cả", command=self.clear_all_rows, font=self.default_font).pack(side=tk.LEFT, padx=5)
        tk.Button(self.device_control_frame, text="💾 Sao lưu cấu hình (Backup)", command=self.backup_on_all_connected, font=self.bold_font, bg="#17a2b8", fg="white").pack(side=tk.LEFT, padx=5)
        
        # -- Backup Path Frame --
        self.path_frame = tk.LabelFrame(self.main_frame, text="Đường dẫn lưu Backup", font=self.title_font, padx=10, pady=5)
        self.path_frame.pack(fill=tk.X, pady=5)
        
        self.backup_path_entry = tk.Entry(self.path_frame, font=self.default_font)
        self.backup_path_entry.insert(0, r"\\storage\HQO-BACKUP\TCT\Switch\SWC-ACC")
        self.backup_path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        tk.Button(self.path_frame, text="📂 Chọn thư mục", command=self.browse_backup_folder, font=self.default_font).pack(side=tk.LEFT)

        # -- CSV Import/Export Frame --
        csv_frame = tk.Frame(self.main_frame)
        csv_frame.pack(fill=tk.X, pady=2)
        tk.Button(csv_frame, text="📤 Xuất khẩu file mẫu CSV", command=self.export_csv_template, font=self.default_font).pack(side=tk.LEFT, padx=5)
        tk.Button(csv_frame, text="📥 Nhập khẩu thiết bị từ CSV", command=self.import_devices_from_csv, font=self.default_font).pack(side=tk.LEFT, padx=5)

        # -- Command Frame --
        self.command_frame = tk.LabelFrame(self.main_frame, text="Lệnh Cấu Hình", font=self.title_font, padx=10, pady=10)
        self.command_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.command_text = scrolledtext.ScrolledText(self.command_frame, wrap=tk.WORD, height=9, font=("Courier New", 10))
        self.command_text.pack(fill=tk.BOTH, expand=True)

        # -- Execute Button --
        self.execute_button = tk.Button(self.main_frame, text="🚀 Thực Thi Lệnh Tới Các Thiết Bị Đã Kết Nối", command=self.execute_commands_on_all, font=self.bold_font, bg="#28a745", fg="white")
        self.execute_button.pack(fill=tk.X, pady=5)

        # -- Log Frame --
        self.log_frame = tk.LabelFrame(self.main_frame, text="Log (Nhật Ký)", font=self.title_font, padx=10, pady=10)
        self.log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.log_text = scrolledtext.ScrolledText(self.log_frame, wrap=tk.WORD, height=10, state='disabled', font=("Courier New", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_text.config(state='disabled')
        self.log_text.see(tk.END)

    def add_device_row(self, ip="", user="", passwd=""):
        row_frame = tk.Frame(self.scrollable_frame)
        row_frame.pack(fill=tk.X, expand=True, pady=2)

        ip_entry = tk.Entry(row_frame, width=30, font=self.default_font)
        ip_entry.insert(0, ip)
        ip_entry.pack(side=tk.LEFT, padx=5, expand=True)

        user_entry = tk.Entry(row_frame, width=20, font=self.default_font)
        user_entry.insert(0, user)
        user_entry.pack(side=tk.LEFT, padx=5, expand=True)

        pass_entry = tk.Entry(row_frame, width=20, show="*", font=self.default_font)
        pass_entry.insert(0, passwd)
        pass_entry.pack(side=tk.LEFT, padx=5, expand=True)

        status_label = tk.Label(row_frame, text="⚪", font=self.bold_font, width=3)
        status_label.pack(side=tk.LEFT, padx=5)

        row_frame.is_connected = False

        # Buttons in each row
        btn_frame = tk.Frame(row_frame)
        btn_frame.pack(side=tk.LEFT, padx=5)

        test_btn = tk.Button(btn_frame, text="Kết nối", command=lambda r=row_frame: self.test_single_connection(r))
        test_btn.pack(side=tk.LEFT, padx=2)
        dup_btn = tk.Button(btn_frame, text="Nhân bản", command=lambda r=row_frame: self.duplicate_row(r))
        dup_btn.pack(side=tk.LEFT, padx=2)
        del_btn = tk.Button(btn_frame, text="Xóa", command=lambda r=row_frame: self.delete_row(r))
        del_btn.pack(side=tk.LEFT, padx=2)

        self.device_rows.append(row_frame)

    def duplicate_row(self, row_frame):
        ip = row_frame.winfo_children()[0].get()
        user = row_frame.winfo_children()[1].get()
        passwd = row_frame.winfo_children()[2].get()
        self.add_device_row(ip, user, passwd)
        self.log(f"Đã nhân bản thiết bị {ip}.")

    def delete_row(self, row_frame):
        ip = row_frame.winfo_children()[0].get()
        self.device_rows.remove(row_frame)
        row_frame.destroy()
        self.log(f"Đã xóa thiết bị {ip}.")
    
    def clear_all_rows(self, confirm=True, add_blank=True):
        if not confirm or messagebox.askokcancel("Xác nhận", "Bạn có chắc chắn muốn xóa tất cả các thiết bị?"):
            for row in self.device_rows:
                row.destroy()
            self.device_rows.clear()
            if add_blank:
                self.add_device_row()
            if confirm:
                self.log("Đã xóa tất cả thiết bị.")

    def _ssh_connect(self, row_frame):
        ip_entry, user_entry, pass_entry, status_label = row_frame.winfo_children()[:4]
        ip, user, passwd = ip_entry.get(), user_entry.get(), pass_entry.get()

        if not all([ip, user, passwd]):
            self.log(f"LỖI: Vui lòng điền đầy đủ thông tin cho thiết bị.")
            return

        self.log(f"Đang kiểm tra kết nối tới {ip}...")
        status_label.config(text="🟡", fg="orange")
        row_frame.is_connected = False
        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            ssh_client.connect(hostname=ip, username=user, password=passwd, port=22, timeout=5)
            self.log(f"THÀNH CÔNG: Kết nối tới {ip} thành công!")
            status_label.config(text="🟢", fg="green")
            row_frame.is_connected = True
        except Exception as e:
            self.log(f"THẤT BẠI: Không thể kết nối tới {ip}. Lỗi: {e}")
            status_label.config(text="🔴", fg="red")
        finally:
            ssh_client.close()

    def test_single_connection(self, row_frame):
        threading.Thread(target=self._ssh_connect, args=(row_frame,), daemon=True).start()

    def test_all_connections(self):
        self.log("Bắt đầu kiểm tra kết nối tất cả các thiết bị...")
        for row in self.device_rows:
            self.test_single_connection(row)

    def _ssh_execute(self, row_frame, commands):
        ip_entry, user_entry, pass_entry, _ = row_frame.winfo_children()[:4]
        ip, user, passwd = ip_entry.get(), user_entry.get(), pass_entry.get()
        self.log(f"Bắt đầu thực thi lệnh trên {ip}...")

        ssh_client = paramiko.SSHClient()
        ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        try:
            ssh_client.connect(hostname=ip, username=user, password=passwd, port=22, timeout=5)
            shell = ssh_client.invoke_shell()
            time.sleep(1)
            all_success = True
            output_buffer = ""

            for command in commands.splitlines():
                cmd_to_send = None
                # HỖ TRỢ <ENTER> và <Y>
                if command.strip().upper() == "<ENTER>":
                    cmd_to_send = "\n"
                elif command.strip().upper() == "<Y>":
                    cmd_to_send = "y\n"
                elif command.strip():
                    cmd_to_send = command.strip() + '\n'
                else:
                    continue
                shell.send(cmd_to_send)
                time.sleep(1)

                recv_output = ""
                while shell.recv_ready():
                    recv_output += shell.recv(4096).decode(errors='ignore')
                    time.sleep(0.2)
                output_buffer += recv_output

                # Phát hiện lỗi thường gặp của Cisco CLI
                if ("% Invalid" in recv_output or
                    "% Incomplete" in recv_output or
                    "% Ambiguous" in recv_output or
                    "Unknown command" in recv_output or
                    "syntax error" in recv_output):
                    self.log(f"LỆNH LỖI trên {ip}: [{command}] → Thông báo: {recv_output.strip()}")
                    all_success = False
                else:
                    if command.strip():
                        self.log(f"ĐÃ GỬI: [{command}] trên {ip} thành công.")

            shell.close()
            if all_success:
                self.log(f"✅ THÀNH CÔNG: Đã thực thi xong tất cả lệnh trên {ip}.")
            else:
                self.log(f"⚠️ CÓ LỖI: Một hoặc nhiều lệnh trên {ip} bị sai cú pháp hoặc thất bại. Vui lòng kiểm tra lại log chi tiết.")

        except Exception as e:
            self.log(f"❌ THẤT BẠI: Lỗi khi thực thi lệnh trên {ip}. Lỗi: {e}")
        finally:
            ssh_client.close()

    def execute_commands_on_all(self):
        commands = self.command_text.get("1.0", tk.END).strip()
        if not commands:
            messagebox.showwarning("Cảnh báo", "Ô lệnh cấu hình đang trống!")
            return
        connected_devices = [row for row in self.device_rows if row.is_connected]
        if not connected_devices:
            messagebox.showwarning("Cảnh báo", "Không có thiết bị nào kết nối thành công để thực thi lệnh.")
            return
        if messagebox.askokcancel("Xác nhận", f"Bạn có chắc chắn muốn thực thi các lệnh này trên {len(connected_devices)} thiết bị?"):
            for row in connected_devices:
                threading.Thread(target=self._ssh_execute, args=(row, commands), daemon=True).start()

    # ----- CSV EXPORT/IMPORT -----
    def export_csv_template(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Lưu file mẫu CSV")
        if file_path:
            try:
                with open(file_path, mode='w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    writer.writerow(['ip', 'username', 'password'])
                self.log(f"Đã xuất khẩu file mẫu CSV tới: {file_path}")
            except Exception as e:
                self.log(f"❌ Không thể xuất khẩu file mẫu. Lỗi: {e}")

    def import_devices_from_csv(self):
        file_path = filedialog.askopenfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")], title="Chọn file CSV thiết bị")
        if file_path:
            try:
                with open(file_path, newline='', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    if reader.fieldnames != ['ip', 'username', 'password']:
                        self.log("❌ Lỗi: File CSV phải có tiêu đề cột: ip, username, password.")
                        return
                    self.clear_all_rows(confirm=False, add_blank=False)
                    count = 0
                    for row in reader:
                        ip = row['ip'].strip()
                        user = row['username'].strip()
                        passwd = row['password'].strip()
                        if ip and user and passwd:
                            self.add_device_row(ip, user, passwd)
                            count += 1
                self.log(f"✅ Đã nhập khẩu {count} thiết bị từ file CSV.")
            except Exception as e:
                self.log(f"❌ Không thể import file CSV. Lỗi: {e}")

    def browse_backup_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            # Chuyển separator sang chuẩn windows nếu cần
            folder_selected = folder_selected.replace("/", "\\")
            self.backup_path_entry.delete(0, tk.END)
            self.backup_path_entry.insert(0, folder_selected)
            self.log(f"Đã thay đổi thư mục lưu backup thành: {folder_selected}")

    # ----- BACKUP FUNCTIONALITY -----
    def parse_hostname_from_config(self, config_output):
        try:
            lines = config_output.splitlines()
            for line in lines:
                if line.strip().startswith("hostname "):
                    return line.strip().split("hostname ", 1)[1].strip()
            return "unknown"
        except Exception:
            return "unknown"

    def _ssh_backup(self, row_frame):
        ip_entry, user_entry, pass_entry, _ = row_frame.winfo_children()[:4]
        ip, user, passwd = ip_entry.get(), user_entry.get(), pass_entry.get()
        
        backup_folder = self.backup_path_entry.get().strip()
        if not backup_folder:
            self.log(f"❌ LỖI: Chưa chọn thư mục lưu backup cho {ip}.")
            return
            
        backup_date = datetime.datetime.now().strftime('%Y-%m-%d')
        
        self.log(f"Đang bắt đầu backup cấu hình cho {ip}...")
        
        device = {
            'device_type': 'cisco_s300',
            'host': ip,
            'username': user,
            'password': passwd,
            'port': 22,
        }
        
        try:
            net_connect = ConnectHandler(**device)
            output = net_connect.send_command_timing(
                "show running-config",
                strip_command=True,
                strip_prompt=True
            )
            
            # Lọc bỏ dòng show running-config
            filtered_lines = [line for line in output.splitlines() if "show running-config" not in line.lower()]
            clean_output = "\n".join(filtered_lines)
            
            # Lấy hostname
            hostname = self.parse_hostname_from_config(clean_output)
            
            # Kiểm tra folder backup, tạo nếu không tồn tại (nếu có quyền)
            if not os.path.exists(backup_folder):
                try:
                    os.makedirs(backup_folder, exist_ok=True)
                except:
                    pass

            file_name = f"{hostname}_{ip}_backup_{backup_date}.txt"
            full_path = os.path.join(backup_folder, file_name)
            
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(clean_output)
            
            self.log(f"✅ BACKUP THÀNH CÔNG: {ip} -> {full_path}")
            net_connect.disconnect()
            
        except Exception as e:
            self.log(f"❌ BACKUP THẤT BẠI tại {ip}: {str(e)}")

    def backup_on_all_connected(self):
        connected_devices = [row for row in self.device_rows if row.is_connected]
        if not connected_devices:
            messagebox.showwarning("Cảnh báo", "Không có thiết bị nào đang kết nối thành công để backup.\nVui lòng 'Kết nối' trước.")
            return
            
        if messagebox.askokcancel("Xác nhận", f"Bạn có muốn backup cấu hình cho {len(connected_devices)} thiết bị đang kết nối?"):
            for row in connected_devices:
                threading.Thread(target=self._ssh_backup, args=(row,), daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = CiscoConfiguratorApp(root)
    root.mainloop()
