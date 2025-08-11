import tkinter as tk
from tkinter import messagebox, ttk
import tkinter.colorchooser
import random

try:
    import kociemba  # Only works for 3x3 cubes
    KOCIEMBA_AVAILABLE = True
except ImportError:
    KOCIEMBA_AVAILABLE = False

U, L, F, R, B, D = 0, 1, 2, 3, 4, 5
face_names = ['U', 'L', 'F', 'R', 'B', 'D']
COLOR_MAP = {
    0: "#FFFFFF",  # White
    1: "#FFA500",  # Orange
    2: "#00FF00",  # Green
    3: "#FF0000",  # Red
    4: "#0000FF",  # Blue
    5: "#FFFF00",  # Yellow
}
COLOR_CHOICES = ["#FFFFFF", "#FFA500", "#00FF00", "#FF0000", "#0000FF", "#FFFF00"]
COLOR_TO_FACE = {v: i for i, v in COLOR_MAP.items()}

# Dynamic cube net positioning based on cube size
def get_cube_net_positions(size):
    return {
        'U': (0, size), 
        'L': (size, 0), 
        'F': (size, size), 
        'R': (size, 2*size), 
        'B': (size, 3*size), 
        'D': (2*size, size)
    }

CELL_SIZE = 30  # Reduced for larger cubes

def solved_face(color, size):
    return [[color for _ in range(size)] for _ in range(size)]

class RubiksCube:
    def __init__(self, size=3):
        self.size = size
        self.state = [solved_face(i, size) for i in range(6)]
        self.move_history = []
        self.cube_net = get_cube_net_positions(size)

    def copy(self):
        import copy
        new_cube = RubiksCube(self.size)
        new_cube.state = copy.deepcopy(self.state)
        new_cube.move_history = self.move_history.copy()
        return new_cube

    def is_solved(self):
        for idx, face in enumerate(self.state):
            color = face[0][0]
            for row in face:
                for sticker in row:
                    if sticker != color:
                        return False
        return True

    def get_facelets_string(self):
        """Only works for 3x3 cubes with kociemba"""
        if self.size != 3:
            return None
            
        cube_order = [U, R, F, D, L, B]
        face_letter = ['U', 'R', 'F', 'D', 'L', 'B']
        color_center_map = {}
        for idx, face in enumerate(self.state):
            center_pos = self.size // 2
            color_center_map[COLOR_MAP[face[center_pos][center_pos]]] = face_letter[cube_order.index(idx)]

        facelets = ""
        for face in cube_order:
            for row in self.state[face]:
                for c in row:
                    color = COLOR_MAP[c] if isinstance(c, int) else c
                    letter = color_center_map.get(color, '?')
                    facelets += letter
        return facelets

    def rotate_face_clockwise(self, face):
        """Rotate any size face clockwise"""
        n = self.size
        self.state[face] = [[self.state[face][n-1-j][i] for j in range(n)] for i in range(n)]

    def rotate_face_counterclockwise(self, face):
        """Rotate any size face counterclockwise"""
        n = self.size
        self.state[face] = [[self.state[face][j][n-1-i] for j in range(n)] for i in range(n)]

    def move_U(self, layer=0):
        """U move for any cube size and layer"""
        if layer == 0:
            self.rotate_face_clockwise(U)
        elif layer == self.size - 1:
            self.rotate_face_counterclockwise(D)
            
        # Rotate the edge pieces
        temp = [self.state[F][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[F][layer][i] = self.state[R][layer][i]
            self.state[R][layer][i] = self.state[B][layer][i]
            self.state[B][layer][i] = self.state[L][layer][i]
            self.state[L][layer][i] = temp[i]

    def move_Up(self, layer=0):
        """U' move for any cube size and layer"""
        if layer == 0:
            self.rotate_face_counterclockwise(U)
        elif layer == self.size - 1:
            self.rotate_face_clockwise(D)
            
        temp = [self.state[F][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[F][layer][i] = self.state[L][layer][i]
            self.state[L][layer][i] = self.state[B][layer][i]
            self.state[B][layer][i] = self.state[R][layer][i]
            self.state[R][layer][i] = temp[i]

    def move_U2(self, layer=0):
        self.move_U(layer)
        self.move_U(layer)

    def move_D(self, layer=0):
        """D move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_clockwise(D)
        elif layer == 0:
            self.rotate_face_counterclockwise(U)
            
        temp = [self.state[F][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[F][layer][i] = self.state[L][layer][i]
            self.state[L][layer][i] = self.state[B][layer][i]
            self.state[B][layer][i] = self.state[R][layer][i]
            self.state[R][layer][i] = temp[i]

    def move_Dp(self, layer=0):
        """D' move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_counterclockwise(D)
        elif layer == 0:
            self.rotate_face_clockwise(U)
            
        temp = [self.state[F][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[F][layer][i] = self.state[R][layer][i]
            self.state[R][layer][i] = self.state[B][layer][i]
            self.state[B][layer][i] = self.state[L][layer][i]
            self.state[L][layer][i] = temp[i]

    def move_D2(self, layer=0):
        self.move_D(layer)
        self.move_D(layer)

    def move_R(self, layer=0):
        """R move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_clockwise(R)
        elif layer == 0:
            self.rotate_face_counterclockwise(L)
            
        temp = [self.state[U][i][layer] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][i][layer] = self.state[F][i][layer]
            self.state[F][i][layer] = self.state[D][i][layer]
            self.state[D][i][layer] = self.state[B][self.size-1-i][self.size-1-layer]
            self.state[B][self.size-1-i][self.size-1-layer] = temp[i]

    def move_Rp(self, layer=0):
        """R' move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_counterclockwise(R)
        elif layer == 0:
            self.rotate_face_clockwise(L)
            
        temp = [self.state[U][i][layer] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][i][layer] = self.state[B][self.size-1-i][self.size-1-layer]
            self.state[B][self.size-1-i][self.size-1-layer] = self.state[D][i][layer]
            self.state[D][i][layer] = self.state[F][i][layer]
            self.state[F][i][layer] = temp[i]

    def move_R2(self, layer=0):
        self.move_R(layer)
        self.move_R(layer)

    def move_L(self, layer=0):
        """L move for any cube size"""
        if layer == 0:
            self.rotate_face_clockwise(L)
        elif layer == self.size - 1:
            self.rotate_face_counterclockwise(R)
            
        temp = [self.state[U][i][layer] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][i][layer] = self.state[B][self.size-1-i][self.size-1-layer]
            self.state[B][self.size-1-i][self.size-1-layer] = self.state[D][i][layer]
            self.state[D][i][layer] = self.state[F][i][layer]
            self.state[F][i][layer] = temp[i]

    def move_Lp(self, layer=0):
        """L' move for any cube size"""
        if layer == 0:
            self.rotate_face_counterclockwise(L)
        elif layer == self.size - 1:
            self.rotate_face_clockwise(R)
            
        temp = [self.state[U][i][layer] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][i][layer] = self.state[F][i][layer]
            self.state[F][i][layer] = self.state[D][i][layer]
            self.state[D][i][layer] = self.state[B][self.size-1-i][self.size-1-layer]
            self.state[B][self.size-1-i][self.size-1-layer] = temp[i]

    def move_L2(self, layer=0):
        self.move_L(layer)
        self.move_L(layer)

    def move_F(self, layer=0):
        """F move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_clockwise(F)
        elif layer == 0:
            self.rotate_face_counterclockwise(B)
            
        temp = [self.state[U][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][layer][i] = self.state[L][self.size-1-i][layer]
            self.state[L][self.size-1-i][layer] = self.state[D][self.size-1-layer][self.size-1-i]
            self.state[D][self.size-1-layer][self.size-1-i] = self.state[R][i][self.size-1-layer]
            self.state[R][i][self.size-1-layer] = temp[i]

    def move_Fp(self, layer=0):
        """F' move for any cube size"""
        layer = self.size - 1 - layer
        if layer == self.size - 1:
            self.rotate_face_counterclockwise(F)
        elif layer == 0:
            self.rotate_face_clockwise(B)
            
        temp = [self.state[U][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][layer][i] = self.state[R][i][self.size-1-layer]
            self.state[R][i][self.size-1-layer] = self.state[D][self.size-1-layer][self.size-1-i]
            self.state[D][self.size-1-layer][self.size-1-i] = self.state[L][self.size-1-i][layer]
            self.state[L][self.size-1-i][layer] = temp[i]

    def move_F2(self, layer=0):
        self.move_F(layer)
        self.move_F(layer)

    def move_B(self, layer=0):
        """B move for any cube size"""
        if layer == 0:
            self.rotate_face_clockwise(B)
        elif layer == self.size - 1:
            self.rotate_face_counterclockwise(F)
            
        temp = [self.state[U][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][layer][i] = self.state[R][i][self.size-1-layer]
            self.state[R][i][self.size-1-layer] = self.state[D][self.size-1-layer][self.size-1-i]
            self.state[D][self.size-1-layer][self.size-1-i] = self.state[L][self.size-1-i][layer]
            self.state[L][self.size-1-i][layer] = temp[i]

    def move_Bp(self, layer=0):
        """B' move for any cube size"""
        if layer == 0:
            self.rotate_face_counterclockwise(B)
        elif layer == self.size - 1:
            self.rotate_face_clockwise(F)
            
        temp = [self.state[U][layer][i] for i in range(self.size)]
        for i in range(self.size):
            self.state[U][layer][i] = self.state[L][self.size-1-i][layer]
            self.state[L][self.size-1-i][layer] = self.state[D][self.size-1-layer][self.size-1-i]
            self.state[D][self.size-1-layer][self.size-1-i] = self.state[R][i][self.size-1-layer]
            self.state[R][i][self.size-1-layer] = temp[i]

    def move_B2(self, layer=0):
        self.move_B(layer)
        self.move_B(layer)

    def execute_move(self, move):
        """Execute move with support for wide moves and slices"""
        # Basic moves for 3x3 compatibility
        move_map = {
            'U': lambda: self.move_U(0), "U'": lambda: self.move_Up(0), 'U2': lambda: self.move_U2(0),
            'D': lambda: self.move_D(0), "D'": lambda: self.move_Dp(0), 'D2': lambda: self.move_D2(0),
            'R': lambda: self.move_R(0), "R'": lambda: self.move_Rp(0), 'R2': lambda: self.move_R2(0),
            'L': lambda: self.move_L(0), "L'": lambda: self.move_Lp(0), 'L2': lambda: self.move_L2(0),
            'F': lambda: self.move_F(0), "F'": lambda: self.move_Fp(0), 'F2': lambda: self.move_F2(0),
            'B': lambda: self.move_B(0), "B'": lambda: self.move_Bp(0), 'B2': lambda: self.move_B2(0),
        }
        
        # Add wide moves for 4x4+ cubes
        if self.size >= 4:
            move_map.update({
                'Uw': lambda: [self.move_U(i) for i in range(2)],
                "Uw'": lambda: [self.move_Up(i) for i in range(2)],
                'Uw2': lambda: [self.move_U2(i) for i in range(2)],
                'Dw': lambda: [self.move_D(i) for i in range(2)],
                "Dw'": lambda: [self.move_Dp(i) for i in range(2)],
                'Dw2': lambda: [self.move_D2(i) for i in range(2)],
                'Rw': lambda: [self.move_R(i) for i in range(2)],
                "Rw'": lambda: [self.move_Rp(i) for i in range(2)],
                'Rw2': lambda: [self.move_R2(i) for i in range(2)],
                'Lw': lambda: [self.move_L(i) for i in range(2)],
                "Lw'": lambda: [self.move_Lp(i) for i in range(2)],
                'Lw2': lambda: [self.move_L2(i) for i in range(2)],
                'Fw': lambda: [self.move_F(i) for i in range(2)],
                "Fw'": lambda: [self.move_Fp(i) for i in range(2)],
                'Fw2': lambda: [self.move_F2(i) for i in range(2)],
                'Bw': lambda: [self.move_B(i) for i in range(2)],
                "Bw'": lambda: [self.move_Bp(i) for i in range(2)],
                'Bw2': lambda: [self.move_B2(i) for i in range(2)],
            })
        
        if move in move_map:
            result = move_map[move]()
            if isinstance(result, list):  # Wide moves return list
                pass
            self.move_history.append(move)
        else:
            raise ValueError(f"Unknown move: {move}")

    def execute_moves(self, moves):
        if isinstance(moves, str):
            moves = moves.split()
        for move in moves:
            self.execute_move(move)

    def generate_scramble(self, length):
        """Generate scramble appropriate for cube size"""
        if self.size == 2:
            moves = ['U', "U'", 'U2', 'R', "R'", 'R2', 'F', "F'", 'F2']
        elif self.size == 3:
            moves = ['U', "U'", 'U2', 'D', "D'", 'D2', 'R', "R'", 'R2', 'L', "L'", 'L2', 'F', "F'", 'F2', 'B', "B'", 'B2']
        else:  # 4x4+ cubes
            moves = ['U', "U'", 'U2', 'D', "D'", 'D2', 'R', "R'", 'R2', 'L', "L'", 'L2', 'F', "F'", 'F2', 'B', "B'", 'B2',
                    'Uw', "Uw'", 'Uw2', 'Dw', "Dw'", 'Dw2', 'Rw', "Rw'", 'Rw2', 'Lw', "Lw'", 'Lw2', 'Fw', "Fw'", 'Fw2', 'Bw', "Bw'", 'Bw2']
        
        scramble = []
        last_move = None
        
        for _ in range(length):
            available_moves = [m for m in moves if m[0] != (last_move[0] if last_move else None)]
            move = random.choice(available_moves)
            scramble.append(move)
            last_move = move
        
        return scramble

class RubiksCubeUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Multi-Size Rubik's Cube Solver (2x2, 3x3, 4x4, 5x5+)")
        self.cube_size = 3
        self.cube = RubiksCube(self.cube_size)
        self.selected_color = 0
        self.scramble_moves = []
        self.solution_moves = []
        self.current_step = 0
        self.original_scrambled_state = None
        self.init_ui()

    def init_ui(self):
        # Cube size selection
        size_frame = tk.Frame(self)
        size_frame.grid(row=0, column=0, columnspan=8, pady=5)
        tk.Label(size_frame, text="Cube Size:", font=('Helvetica', 12, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.size_var = tk.StringVar(value="3")
        size_combo = ttk.Combobox(size_frame, textvariable=self.size_var, values=["2", "3", "4", "5", "6", "7"], 
                                 width=5, state="readonly")
        size_combo.pack(side=tk.LEFT, padx=5)
        size_combo.bind('<<ComboboxSelected>>', self.change_cube_size)
        
        tk.Button(size_frame, text="Apply Size", bg="#4CAF50", fg="white", 
                 command=self.apply_cube_size).pack(side=tk.LEFT, padx=5)

        # Dynamic canvas size based on cube size
        canvas_width = (4 * self.cube_size + 1) * CELL_SIZE
        canvas_height = (3 * self.cube_size + 1) * CELL_SIZE
        
        # Main canvas for cube display
        self.canvas = tk.Canvas(self, width=canvas_width, height=canvas_height, bg="grey")
        self.canvas.grid(row=1, column=0, columnspan=8, padx=5, pady=5)
        self.canvas.bind('<Button-1>', self.on_canvas_click)

        # Status label
        self.status_var = tk.StringVar()
        self.status_label = tk.Label(self, textvariable=self.status_var, font=('Helvetica', 12, 'bold'))
        self.status_label.grid(row=2, column=0, columnspan=8, pady=5)

        # Color Palette
        color_frame = tk.Frame(self)
        color_frame.grid(row=3, column=0, columnspan=8, pady=5)
        tk.Label(color_frame, text="Select Color:", font=('Helvetica', 10, 'bold')).pack()
        
        color_button_frame = tk.Frame(color_frame)
        color_button_frame.pack(pady=5)
        for i, color_hex in enumerate(COLOR_CHOICES):
            tk.Button(color_button_frame, bg=color_hex, width=4, height=2, 
                     command=lambda idx=i: self.choose_color(idx)).pack(side=tk.LEFT, padx=2)

        # Scramble section
        scramble_frame = tk.LabelFrame(self, text="Scramble Cube", font=('Helvetica', 10, 'bold'))
        scramble_frame.grid(row=4, column=0, columnspan=8, padx=5, pady=5, sticky="ew")

        # Scramble length input
        length_frame = tk.Frame(scramble_frame)
        length_frame.pack(pady=5)
        tk.Label(length_frame, text="Scramble Length:").pack(side=tk.LEFT)
        self.scramble_length_var = tk.StringVar(value="20")
        scramble_spinbox = tk.Spinbox(length_frame, from_=1, to=100, width=5, textvariable=self.scramble_length_var)
        scramble_spinbox.pack(side=tk.LEFT, padx=5)
        tk.Button(length_frame, text="Scramble", bg="#4CAF50", fg="white", 
                 command=self.scramble).pack(side=tk.LEFT, padx=5)

        # Scramble moves display
        self.scramble_moves_var = tk.StringVar()
        tk.Label(scramble_frame, textvariable=self.scramble_moves_var, wraplength=600, 
                justify=tk.LEFT, font=('Helvetica', 9)).pack(pady=5)

        # Control buttons
        button_frame = tk.Frame(self)
        button_frame.grid(row=5, column=0, columnspan=8, pady=10)
        tk.Button(button_frame, text="Reset", bg="#888", fg="white", width=10,
                 command=self.reset).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Solve", bg="#2196F3", fg="white", width=10,
                 command=self.solve).pack(side=tk.LEFT, padx=5)

        # Solution section
        self.solution_frame = tk.LabelFrame(self, text="Solution Steps", font=('Helvetica', 10, 'bold'))
        self.solution_frame.grid(row=6, column=0, columnspan=8, padx=5, pady=5, sticky="ew")
        self.solution_frame.grid_remove()  # Initially hidden

        # Step controls
        step_control_frame = tk.Frame(self.solution_frame)
        step_control_frame.pack(pady=5)
        
        self.next_step_btn = tk.Button(step_control_frame, text="Next Step", bg="#4CAF50", fg="white",
                                      command=self.next_step, width=12)
        self.next_step_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_steps_btn = tk.Button(step_control_frame, text="Reset Steps", bg="#FF9800", fg="white",
                                        command=self.reset_steps, width=12)
        self.reset_steps_btn.pack(side=tk.LEFT, padx=5)
        
        self.replay_btn = tk.Button(step_control_frame, text="Replay Solution", bg="#9C27B0", fg="white",
                                   command=self.replay_solution, width=12)
        self.replay_btn.pack(side=tk.LEFT, padx=5)

        # Step info
        self.step_info_var = tk.StringVar()
        tk.Label(self.solution_frame, textvariable=self.step_info_var, font=('Helvetica', 10)).pack(pady=5)

        # Solution moves display
        self.solution_moves_var = tk.StringVar()
        tk.Label(self.solution_frame, textvariable=self.solution_moves_var, wraplength=600,
                justify=tk.LEFT, font=('Helvetica', 9)).pack(pady=5)

        # Current move display
        self.current_move_var = tk.StringVar()
        tk.Label(self.solution_frame, textvariable=self.current_move_var, font=('Helvetica', 12, 'bold'),
                fg="red").pack(pady=5)

        self.redraw()
        self.update_status()

    def change_cube_size(self, event=None):
        """Handle cube size selection change"""
        pass

    def apply_cube_size(self):
        """Apply the selected cube size"""
        try:
            new_size = int(self.size_var.get())
            if new_size < 2 or new_size > 10:
                messagebox.showerror("Error", "Cube size must be between 2 and 10")
                return
                
            self.cube_size = new_size
            self.cube = RubiksCube(self.cube_size)
            
            # Update canvas size
            canvas_width = (4 * self.cube_size + 1) * CELL_SIZE
            canvas_height = (3 * self.cube_size + 1) * CELL_SIZE
            self.canvas.config(width=canvas_width, height=canvas_height)
            
            # Reset everything
            self.reset()
            self.title(f"Multi-Size Rubik's Cube Solver - {self.cube_size}x{self.cube_size}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid cube size")

    def facelet_coords(self, face, i, j):
        row0, col0 = self.cube.cube_net[face_names[face]]
        x0, y0 = (col0 + j) * CELL_SIZE, (row0 + i) * CELL_SIZE
        return x0, y0

    def redraw(self):
        self.canvas.delete("all")
        for f_idx, face in enumerate(self.cube.state):
            for i in range(self.cube_size):
                for j in range(self.cube_size):
                    color = self.cube.state[f_idx][i][j]
                    if isinstance(color, int) and color in COLOR_MAP:
                        color_hex = COLOR_MAP[color]
                    else:
                        color_hex = color
                    x0, y0 = self.facelet_coords(f_idx, i, j)
                    self.canvas.create_rectangle(
                        x0, y0, x0 + CELL_SIZE, y0 + CELL_SIZE,
                        fill=color_hex, outline="black", width=1
                    )

    def choose_color(self, idx):
        self.selected_color = idx
        self.status_var.set(f"Selected color: {['White','Orange','Green','Red','Blue','Yellow'][idx]}")

    def on_canvas_click(self, event):
        face_and_coords = self.get_sticker_from_xy(event.x, event.y)
        if face_and_coords:
            face, i, j = face_and_coords
            self.cube.state[face][i][j] = self.selected_color
            self.redraw()
            self.status_var.set(f"Sticker {(face_names[face], i, j)} set to {['White','Orange','Green','Red','Blue','Yellow'][self.selected_color]}.")

    def get_sticker_from_xy(self, x, y):
        for face in range(6):
            for i in range(self.cube_size):
                for j in range(self.cube_size):
                    x0, y0 = self.facelet_coords(face, i, j)
                    if x0 <= x <= x0+CELL_SIZE and y0 <= y <= y0+CELL_SIZE:
                        return face, i, j
        return None

    def reset(self):
        self.cube = RubiksCube(self.cube_size)
        self.scramble_moves = []
        self.solution_moves = []
        self.current_step = 0
        self.original_scrambled_state = None
        self.solution_frame.grid_remove()
        self.scramble_moves_var.set("")
        self.redraw()
        self.update_status()

    def scramble(self):
        try:
            length = int(self.scramble_length_var.get())
            if length < 1 or length > 200:
                messagebox.showerror("Error", "Scramble length must be between 1 and 200")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number for scramble length")
            return

        # Generate scramble
        self.scramble_moves = self.cube.generate_scramble(length)
        
        # Apply scramble to cube
        self.cube.execute_moves(self.scramble_moves)
        
        # Update display
        self.redraw()
        self.scramble_moves_var.set(f"Scramble moves ({len(self.scramble_moves)}): {' '.join(self.scramble_moves)}")
        self.status_var.set(f"{self.cube_size}x{self.cube_size} cube scrambled with {len(self.scramble_moves)} moves!")
        
        # Reset solution state
        self.solution_moves = []
        self.current_step = 0
        self.solution_frame.grid_remove()

    def update_status(self):
        if self.cube.is_solved():
            self.status_var.set(f"{self.cube_size}x{self.cube_size} Cube is SOLVED! 🎉")
        else:
            self.status_var.set(f"{self.cube_size}x{self.cube_size} Cube - Click stickers to set colors, scramble to mix, then solve!")

    def solve(self):
        if self.cube_size != 3:
            messagebox.showinfo("Solver Limitation", 
                               f"Automatic solving is only available for 3x3 cubes.\
"
                               f"For {self.cube_size}x{self.cube_size} cubes, you can:\
"
                               f"• Use the scramble feature to practice\
"
                               f"• Manually solve using cube notation\
"
                               f"• Use external solver apps/websites")
            return
            
        if not KOCIEMBA_AVAILABLE:
            messagebox.showinfo("Info", "Python kociemba solver not installed. Run: pip install kociemba")
            return
        
        try:
            # Store original scrambled state for step-by-step replay
            import copy
            self.original_scrambled_state = copy.deepcopy(self.cube.state)
            
            # Get solution
            cubestring = self.cube.get_facelets_string()
            if cubestring is None or len(cubestring) != 54 or "?" in cubestring:
                messagebox.showerror("Cube Error", "Cube not fully colored or has ambiguous colors.")
                return
            
            solution = kociemba.solve(cubestring)
            if solution == "Error":
                messagebox.showerror("Solver Error", "Cube is not solvable")
                return
                
            self.solution_moves = solution.split() if solution.strip() else []
            
            # Apply solution immediately to show solved state
            self.cube.execute_moves(self.solution_moves)
            self.redraw()
            
            # Show solution interface
            self.current_step = len(self.solution_moves)  # Set as complete
            self.solution_frame.grid()
            self.solution_moves_var.set(f"Full solution ({len(self.solution_moves)} moves): {solution}")
            self.step_info_var.set(f"3x3 Cube solved in {len(self.solution_moves)} moves! Use 'Replay Solution' to see step-by-step.")
            self.current_move_var.set("")
            
            # Update button states
            self.update_solution_buttons()
            
            self.status_var.set("3x3 Cube SOLVED! 🎉 Click 'Replay Solution' to see step-by-step.")
            
        except Exception as e:
            messagebox.showerror("Solver Error", f"Could not solve cube: {str(e)}")

    def replay_solution(self):
        """Reset to scrambled state to replay solution step by step"""
        if self.original_scrambled_state is None:
            messagebox.showinfo("Info", "No scrambled state available. Please scramble and solve first.")
            return
        
        import copy
        self.cube.state = copy.deepcopy(self.original_scrambled_state)
        self.current_step = 0
        self.redraw()
        self.step_info_var.set(f"Ready to replay solution step by step. Step 0 of {len(self.solution_moves)}")
        self.current_move_var.set("Click 'Next Step' to start")
        self.update_solution_buttons()

    def next_step(self):
        """Execute next move in solution"""
        if self.current_step >= len(self.solution_moves):
            self.status_var.set("Solution already complete!")
            return
        
        # Execute the next move
        move = self.solution_moves[self.current_step]
        self.cube.execute_move(move)
        self.current_step += 1
        
        # Update display
        self.redraw()
        
        if self.current_step >= len(self.solution_moves):
            self.step_info_var.set(f"Solution complete! All {len(self.solution_moves)} moves executed.")
            self.current_move_var.set("CUBE SOLVED! 🎉")
            self.status_var.set("Step-by-step solution complete! Cube is solved! 🎉")
        else:
            self.step_info_var.set(f"Step {self.current_step} of {len(self.solution_moves)}")
            self.current_move_var.set(f"Just executed: {move}")
        
        self.update_solution_buttons()

    def reset_steps(self):
        """Reset to scrambled state during step-by-step solution"""
        if self.original_scrambled_state is None:
            messagebox.showinfo("Info", "No original state to reset to.")
            return
        
        import copy
        self.cube.state = copy.deepcopy(self.original_scrambled_state)
        self.current_step = 0
        self.redraw()
        self.step_info_var.set(f"Reset to scrambled state. Step 0 of {len(self.solution_moves)}")
        self.current_move_var.set("Click 'Next Step' to start")
        self.update_solution_buttons()

    def update_solution_buttons(self):
        """Update button states based on current step"""
        if self.current_step >= len(self.solution_moves):
            # Solution complete
            self.next_step_btn.config(state="disabled", text="Complete!")
            self.replay_btn.config(state="normal")
            self.reset_steps_btn.config(state="normal")
        else:
            # Solution in progress
            self.next_step_btn.config(state="normal", text="Next Step")
            self.replay_btn.config(state="normal")
            self.reset_steps_btn.config(state="normal")

if __name__ == "__main__":
    app = RubiksCubeUI()
    app.mainloop()