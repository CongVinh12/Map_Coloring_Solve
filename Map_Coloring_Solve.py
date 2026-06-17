import tkinter as tk
from tkinter import ttk
import time
import threading
import random

class MapColoringApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Map Coloring")
        self.root.geometry("800x550")
        self.root.resizable(False, False)

        # Định nghĩa đồ thị bản đồ Úc (Nodes & Edges)
        self.nodes = ["WA", "NT", "SA", "Q", "NSW", "V", "T"]
        self.edges = [
            ("WA", "NT"), ("WA", "SA"), 
            ("NT", "SA"), ("NT", "Q"), 
            ("SA", "Q"), ("SA", "NSW"), ("SA", "V"), 
            ("Q", "NSW"), ("NSW", "V")
        ]
        
        # Tọa độ vẽ
        self.positions = {
            "WA": (100, 200), "NT": (250, 100), "SA": (250, 300),
            "Q": (400, 150), "NSW": (400, 300), "V": (350, 420),
            "T": (380, 500)
        }
        
        self.colors = ["#FF5252", "#4CAF50", "#2196F3"] # Red, Green, Blue
        self.color_names = ["Đỏ", "Xanh lá", "Xanh dương"]
        self.default_color = "#E0E0E0" # Xám (Chưa tô)
        
        self.node_objects = {}
        self.is_solving = False
        self.stop_requested = False

        self.setup_ui()
        self.draw_graph()

    def setup_ui(self):
        # Frame trái: Cấu hình và Log
        left_frame = tk.Frame(self.root, width=300, padx=10, pady=10)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(left_frame, text="TÔ MÀU BẢN ĐỒ (CSP)", font=("Arial", 14, "bold")).pack(pady=10)


        # Nút điều khiển
        self.btn_reset = tk.Button(left_frame, text="Khôi phục trạng thái", bg="#FF9800", fg="white", font=("Arial", 10, "bold"), command=self.reset_graph)
        self.btn_reset.pack(fill=tk.X, pady=5)

        tk.Label(left_frame, text="Chọn thuật toán:").pack(pady=(15,0))
        self.algo_var = tk.StringVar(value="Backtracking")
        self.algo_cb = ttk.Combobox(left_frame, textvariable=self.algo_var, state="readonly", values=["Backtracking", "Min-Conflicts"])
        self.algo_cb.pack(fill=tk.X, pady=5)

        self.btn_solve = tk.Button(left_frame, text="Giải Ngay", bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), command=self.start_solving)
        self.btn_solve.pack(fill=tk.X, pady=5)

        self.btn_stop = tk.Button(left_frame, text="Dừng", bg="#F44336", fg="white", font=("Arial", 10, "bold"), state=tk.DISABLED, command=self.stop_solving)
        self.btn_stop.pack(fill=tk.X, pady=5)

        # Log
        tk.Label(left_frame, text="Tiến trình (Log):").pack(pady=(15,0))
        self.log_text = tk.Text(left_frame, height=15, width=30, font=("Courier", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Frame ohải: Canvas vẽ đồ thị
        right_frame = tk.Frame(self.root, bg="white", bd=2, relief="sunken")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(right_frame, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

    def log(self, message):
        def update():
            self.log_text.insert(tk.END, message + "\n")
            self.log_text.see(tk.END)
        self.root.after(0, update)

    def draw_graph(self):
        self.canvas.delete("all")
        self.node_objects.clear()

        # Vẽ các cạnh
        for u, v in self.edges:
            x1, y1 = self.positions[u]
            x2, y2 = self.positions[v]
            self.canvas.create_line(x1, y1, x2, y2, width=3, fill="#9E9E9E", tags="edge")

        # Vẽ các đỉnnh
        r = 25
        for node in self.nodes:
            x, y = self.positions[node]
            circle = self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=self.default_color, outline="#616161", width=2)
            text = self.canvas.create_text(x, y, text=node, font=("Arial", 12, "bold"))
            self.node_objects[node] = circle

    def update_node_color(self, node, color_hex):
        """Cập nhật màu UI an toàn từ luồng phụ"""
        circle_id = self.node_objects[node]
        self.root.after(0, lambda: self.canvas.itemconfig(circle_id, fill=color_hex))
        time.sleep(0.3) 

    def reset_graph(self):
        if self.is_solving: return
        self.log_text.delete(1.0, tk.END)
        for node in self.nodes:
            self.canvas.itemconfig(self.node_objects[node], fill=self.default_color)

    def start_solving(self):
        if self.is_solving: return
        self.is_solving = True
        self.stop_requested = False
        
        self.btn_solve.config(state=tk.DISABLED)
        self.btn_reset.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        
        self.reset_graph()
        algo = self.algo_var.get()
        self.log(f"--- Bắt đầu: {algo} ---")
        
        threading.Thread(target=self.solve_thread, args=(algo,), daemon=True).start()

    def stop_solving(self):
        self.stop_requested = True
        self.log("Yêu cầu dừng...")

    def solve_thread(self, algo):
        success = False
        if algo == "Backtracking":
            success = self.run_backtracking()
        elif algo == "Min-Conflicts":
            success = self.run_min_conflicts()

        if self.stop_requested:
            self.log("Đã dừng thuật toán!")
        elif success:
            self.log("=> THÀNH CÔNG: Đã tìm được cấu hình hợp lệ!")
        else:
            self.log("=> THẤT BẠI: Không tìm được giải pháp!")

        self.root.after(0, self.finish_solving)

    def finish_solving(self):
        self.is_solving = False
        self.btn_solve.config(state=tk.NORMAL)
        self.btn_reset.config(state=tk.NORMAL)
        self.btn_stop.config(state=tk.DISABLED)

    # Thuật toán CSP

    def is_safe(self, node, color_idx, assignment):
        """Kiểm tra xem việc gán màu cho node có vi phạm ràng buộc không"""
        for u, v in self.edges:
            if u == node and v in assignment and assignment[v] == color_idx:
                return False
            if v == node and u in assignment and assignment[u] == color_idx:
                return False
        return True

    def run_backtracking(self):
        assignment = {} # Lưu trạng thái: {node: color_index}
        
        def backtrack():
            if self.stop_requested: return False
            if len(assignment) == len(self.nodes): return True # Đã tô màu xong tất cả
            
            # Chọn biến chưa được gán (chọn theo thứ tự danh sách)
            unassigned = [n for n in self.nodes if n not in assignment]
            node = unassigned[0]
            
            for color_idx, color_hex in enumerate(self.colors):
                self.log(f"Thử {self.color_names[color_idx]} cho {node}")
                self.update_node_color(node, color_hex)
                
                if self.is_safe(node, color_idx, assignment):
                    assignment[node] = color_idx
                    self.log(f"-> Hợp lệ. Tiếp tục...")
                    
                    if backtrack(): return True
                    
                    # Backtrack (Quay lui)
                    del assignment[node]
                    self.log(f"<- Quay lui tại {node}")
                    self.update_node_color(node, self.default_color)
                else:
                    self.log(f"-> Xung đột! Bỏ qua.")
            
            return False
            
        return backtrack()

    def run_min_conflicts(self):
        # Khởi tạo: Gán màu ngẫu nhiên cho TOÀN BỘ các node
        assignment = {n: random.randint(0, 2) for n in self.nodes}
        for n, c_idx in assignment.items():
            self.update_node_color(n, self.colors[c_idx])
            
        def count_conflicts(node, color_idx, current_assignment):
            conflicts = 0
            for u, v in self.edges:
                if u == node and current_assignment.get(v) == color_idx: conflicts += 1
                if v == node and current_assignment.get(u) == color_idx: conflicts += 1
            return conflicts

        max_steps = 100
        for step in range(max_steps):
            if self.stop_requested: return False
            
            # Tìm danh sách các node đang bị xung đột
            conflicted_nodes = []
            for n in self.nodes:
                if count_conflicts(n, assignment[n], assignment) > 0:
                    conflicted_nodes.append(n)
                    
            if not conflicted_nodes:
                self.log(f"Hoàn thành sau {step} bước!")
                return True # Không còn xung đột nào
                
            # Chọn ngẫu nhiên 1 node đang bị lỗi để sửa
            node_to_fix = random.choice(conflicted_nodes)
            self.log(f"Bước {step+1}: Chọn {node_to_fix} (đang lỗi)")
            
            # Tìm màu gây ra ít xung đột nhất cho node này
            min_conflicts = float('inf')
            best_colors = []
            
            for color_idx in range(3):
                c = count_conflicts(node_to_fix, color_idx, assignment)
                if c < min_conflicts:
                    min_conflicts = c
                    best_colors = [color_idx]
                elif c == min_conflicts:
                    best_colors.append(color_idx)
                    
            # Nếu có nhiều màu cùng số lỗi ít nhất, chọn ngẫu nhiên
            chosen_color = random.choice(best_colors)
            assignment[node_to_fix] = chosen_color
            
            self.log(f"-> Đổi {node_to_fix} sang {self.color_names[chosen_color]}")
            self.update_node_color(node_to_fix, self.colors[chosen_color])
            
        self.log("Vượt quá số bước tối đa")
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = MapColoringApp(root)
    root.mainloop()