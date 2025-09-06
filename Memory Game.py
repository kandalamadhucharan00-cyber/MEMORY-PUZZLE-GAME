import tkinter as tk
from tkinter import messagebox
import random
import time
from threading import Timer

class MemoryPuzzleGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🧠 Memory Puzzle Game")
        self.root.geometry("800x700")
        self.root.configure(bg='#2c3e50')
        self.root.resizable(False, False)
        
        # Game settings
        self.grid_size = 4  # 4x4 grid (can be changed)
        self.total_pairs = (self.grid_size * self.grid_size) // 2
        self.time_limit = 120  # 2 minutes
        
        # Game state
        self.cards = []
        self.card_values = []
        self.flipped_cards = []
        self.matched_pairs = 0
        self.moves = 0
        self.score = 0
        self.time_left = self.time_limit
        self.game_active = False
        self.timer = None
        
        # Card symbols/emojis
        self.symbols = ['🎯', '🎨', '🎪', '🎭', '🎸', '🎲', '🎮', '🎺',
                       '🏆', '🏀', '⚽', '🎾', '🏈', '🏐', '🎳', '🏓',
                       '🌟', '⭐', '✨', '💫', '🌙', '☀️', '🌈', '⚡',
                       '🔥', '💎', '🎀', '🎁', '🎂', '🍀', '🌸', '🦋']
        
        self.setup_ui()
        self.new_game()
    
    def setup_ui(self):
        """Set up the user interface."""
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=10)
        
        title_label = tk.Label(title_frame, text="🧠 Memory Puzzle Game", 
                              font=('Arial', 24, 'bold'), 
                              fg='#ecf0f1', bg='#2c3e50')
        title_label.pack()
        
        # Stats frame
        stats_frame = tk.Frame(self.root, bg='#34495e', relief=tk.RAISED, bd=2)
        stats_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Time display
        self.time_label = tk.Label(stats_frame, text=f"⏰ Time: {self.time_limit}s", 
                                  font=('Arial', 14, 'bold'), 
                                  fg='#e74c3c', bg='#34495e')
        self.time_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Moves display
        self.moves_label = tk.Label(stats_frame, text="🎯 Moves: 0", 
                                   font=('Arial', 14, 'bold'), 
                                   fg='#3498db', bg='#34495e')
        self.moves_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Score display
        self.score_label = tk.Label(stats_frame, text="⭐ Score: 0", 
                                   font=('Arial', 14, 'bold'), 
                                   fg='#f39c12', bg='#34495e')
        self.score_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Pairs found display
        self.pairs_label = tk.Label(stats_frame, text=f"💝 Pairs: 0/{self.total_pairs}", 
                                   font=('Arial', 14, 'bold'), 
                                   fg='#2ecc71', bg='#34495e')
        self.pairs_label.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Game board frame
        self.board_frame = tk.Frame(self.root, bg='#2c3e50')
        self.board_frame.pack(pady=20)
        
        # Control buttons frame
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(pady=10)
        
        # New Game button
        self.new_game_btn = tk.Button(control_frame, text="🎮 New Game", 
                                     font=('Arial', 12, 'bold'),
                                     bg='#27ae60', fg='white', 
                                     command=self.new_game,
                                     relief=tk.RAISED, bd=3,
                                     padx=20, pady=5)
        self.new_game_btn.pack(side=tk.LEFT, padx=10)
        
        # Pause/Resume button
        self.pause_btn = tk.Button(control_frame, text="⏸️ Pause", 
                                  font=('Arial', 12, 'bold'),
                                  bg='#f39c12', fg='white', 
                                  command=self.toggle_pause,
                                  relief=tk.RAISED, bd=3,
                                  padx=20, pady=5)
        self.pause_btn.pack(side=tk.LEFT, padx=10)
        
        # Difficulty buttons
        difficulty_frame = tk.Frame(self.root, bg='#2c3e50')
        difficulty_frame.pack(pady=5)
        
        tk.Label(difficulty_frame, text="Difficulty:", 
                font=('Arial', 10, 'bold'), 
                fg='#ecf0f1', bg='#2c3e50').pack(side=tk.LEFT)
        
        tk.Button(difficulty_frame, text="Easy (3x4)", 
                 command=lambda: self.set_difficulty(3, 4),
                 bg='#2ecc71', fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(difficulty_frame, text="Normal (4x4)", 
                 command=lambda: self.set_difficulty(4, 4),
                 bg='#3498db', fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        tk.Button(difficulty_frame, text="Hard (5x4)", 
                 command=lambda: self.set_difficulty(5, 4),
                 bg='#e74c3c', fg='white', font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
    
    def set_difficulty(self, rows, cols):
        """Set game difficulty and restart."""
        self.grid_size = rows
        self.cols = cols
        self.total_pairs = (rows * cols) // 2
        
        # Adjust time limit based on difficulty
        if rows == 3:
            self.time_limit = 90
        elif rows == 4:
            self.time_limit = 120
        else:
            self.time_limit = 180
            
        self.new_game()
    
    def create_board(self):
        """Create the game board with cards."""
        # Clear existing board
        for widget in self.board_frame.winfo_children():
            widget.destroy()
        
        self.cards = []
        
        # Calculate board dimensions
        rows = self.grid_size
        cols = getattr(self, 'cols', 4)
        
        # Create card grid
        for row in range(rows):
            card_row = []
            for col in range(cols):
                card = tk.Button(self.board_frame, 
                               text="❓", 
                               font=('Arial', 20, 'bold'),
                               width=4, height=2,
                               bg='#34495e', fg='#ecf0f1',
                               relief=tk.RAISED, bd=3,
                               command=lambda r=row, c=col: self.flip_card(r, c))
                card.grid(row=row, column=col, padx=2, pady=2)
                card_row.append(card)
            self.cards.append(card_row)
    
    def generate_card_values(self):
        """Generate random card values (pairs)."""
        rows = self.grid_size
        cols = getattr(self, 'cols', 4)
        total_cards = rows * cols
        
        # Select random symbols for this game
        selected_symbols = random.sample(self.symbols, self.total_pairs)
        
        # Create pairs
        values = selected_symbols * 2
        
        # If odd number of cards, add one more symbol
        if total_cards % 2 == 1:
            values.append(random.choice(self.symbols))
        
        # Shuffle the values
        random.shuffle(values)
        
        # Convert to 2D array
        self.card_values = []
        index = 0
        for row in range(rows):
            row_values = []
            for col in range(cols):
                if index < len(values):
                    row_values.append(values[index])
                    index += 1
            self.card_values.append(row_values)
    
    def flip_card(self, row, col):
        """Handle card flip."""
        if not self.game_active:
            return
        
        card = self.cards[row][col]
        
        # Don't flip if card is already flipped or matched
        if card.cget('bg') in ['#2ecc71', '#e67e22'] or (row, col) in self.flipped_cards:
            return
        
        # Don't allow more than 2 cards to be flipped at once
        if len(self.flipped_cards) >= 2:
            return
        
        # Flip the card
        card.config(text=self.card_values[row][col], bg='#e67e22', fg='white')
        self.flipped_cards.append((row, col))
        
        # Check for match when 2 cards are flipped
        if len(self.flipped_cards) == 2:
            self.moves += 1
            self.update_stats()
            self.root.after(1000, self.check_match)  # Delay to show both cards
    
    def check_match(self):
        """Check if the two flipped cards match."""
        if len(self.flipped_cards) != 2:
            return
        
        row1, col1 = self.flipped_cards[0]
        row2, col2 = self.flipped_cards[1]
        
        card1 = self.cards[row1][col1]
        card2 = self.cards[row2][col2]
        
        if self.card_values[row1][col1] == self.card_values[row2][col2]:
            # Match found!
            card1.config(bg='#2ecc71', text='✅')
            card2.config(bg='#2ecc71', text='✅')
            self.matched_pairs += 1
            
            # Calculate score (bonus for time remaining and fewer moves)
            time_bonus = max(0, self.time_left * 2)
            move_bonus = max(0, 100 - self.moves * 2)
            self.score += 100 + time_bonus + move_bonus
            
            # Check if game is won
            if self.matched_pairs == self.total_pairs:
                self.game_won()
        else:
            # No match, flip cards back
            card1.config(text="❓", bg='#34495e', fg='#ecf0f1')
            card2.config(text="❓", bg='#34495e', fg='#ecf0f1')
        
        self.flipped_cards = []
        self.update_stats()
    
    def update_timer(self):
        """Update the game timer."""
        if self.game_active and self.time_left > 0:
            self.time_left -= 1
            
            # Change color based on remaining time
            if self.time_left <= 30:
                color = '#e74c3c'  # Red
            elif self.time_left <= 60:
                color = '#f39c12'  # Orange
            else:
                color = '#2ecc71'  # Green
            
            self.time_label.config(text=f"⏰ Time: {self.time_left}s", fg=color)
            
            if self.time_left == 0:
                self.game_over()
            else:
                self.timer = Timer(1.0, self.update_timer)
                self.timer.start()
    
    def update_stats(self):
        """Update the statistics display."""
        self.moves_label.config(text=f"🎯 Moves: {self.moves}")
        self.score_label.config(text=f"⭐ Score: {self.score}")
        self.pairs_label.config(text=f"💝 Pairs: {self.matched_pairs}/{self.total_pairs}")
    
    def new_game(self):
        """Start a new game."""
        # Stop current timer
        if self.timer:
            self.timer.cancel()
        
        # Reset game state
        self.matched_pairs = 0
        self.moves = 0
        self.score = 0
        self.time_left = self.time_limit
        self.flipped_cards = []
        self.game_active = True
        
        # Create new board and cards
        self.create_board()
        self.generate_card_values()
        self.update_stats()
        
        # Reset pause button
        self.pause_btn.config(text="⏸️ Pause")
        
        # Start timer
        self.time_label.config(text=f"⏰ Time: {self.time_left}s", fg='#2ecc71')
        self.update_timer()
        
        # Show brief instructions
        self.show_instructions()
    
    def show_instructions(self):
        """Show game instructions."""
        instructions = (
            "🎯 MEMORY PUZZLE GAME 🎯\n\n"
            "HOW TO PLAY:\n"
            "• Click cards to flip and reveal symbols\n"
            "• Find matching pairs by remembering positions\n"
            "• Match all pairs before time runs out\n"
            "• Fewer moves = higher score!\n\n"
            "SCORING:\n"
            "• Base points: 100 per pair\n"
            "• Time bonus: 2 points per second remaining\n"
            "• Move bonus: Points for efficiency\n\n"
            "Good luck! 🍀"
        )
        
        messagebox.showinfo("Game Instructions", instructions)
    
    def toggle_pause(self):
        """Pause or resume the game."""
        if self.game_active:
            # Pause game
            self.game_active = False
            if self.timer:
                self.timer.cancel()
            self.pause_btn.config(text="▶️ Resume")
            
            # Hide all cards
            for row in self.cards:
                for card in row:
                    if card.cget('bg') not in ['#2ecc71']:  # Don't hide matched pairs
                        card.config(text="⏸️", bg='#7f8c8d')
        else:
            # Resume game
            self.game_active = True
            self.pause_btn.config(text="⏸️ Pause")
            
            # Show cards again
            for row in range(len(self.cards)):
                for col in range(len(self.cards[row])):
                    card = self.cards[row][col]
                    if card.cget('bg') == '#7f8c8d':
                        card.config(text="❓", bg='#34495e')
            
            # Restart timer
            self.update_timer()
    
    def game_won(self):
        """Handle game win."""
        self.game_active = False
        if self.timer:
            self.timer.cancel()
        
        # Calculate final score with completion bonus
        completion_bonus = 500
        self.score += completion_bonus
        
        result = (
            f"🎉 CONGRATULATIONS! 🎉\n\n"
            f"You won the game!\n\n"
            f"📊 FINAL STATS:\n"
            f"⏰ Time Remaining: {self.time_left} seconds\n"
            f"🎯 Total Moves: {self.moves}\n"
            f"💝 Pairs Found: {self.matched_pairs}/{self.total_pairs}\n"
            f"⭐ Final Score: {self.score}\n\n"
            f"🏆 Performance Rating: {self.get_performance_rating()}"
        )
        
        messagebox.showinfo("Game Won!", result)
        self.update_stats()
    
    def game_over(self):
        """Handle game over (time up)."""
        self.game_active = False
        
        result = (
            f"⏰ TIME'S UP! ⏰\n\n"
            f"Game Over!\n\n"
            f"📊 FINAL STATS:\n"
            f"🎯 Total Moves: {self.moves}\n"
            f"💝 Pairs Found: {self.matched_pairs}/{self.total_pairs}\n"
            f"⭐ Final Score: {self.score}\n\n"
            f"Better luck next time! 🍀"
        )
        
        messagebox.showinfo("Game Over", result)
    
    def get_performance_rating(self):
        """Calculate performance rating based on score and efficiency."""
        if self.score >= 2000:
            return "🏆 MASTER - Outstanding!"
        elif self.score >= 1500:
            return "🥇 EXPERT - Excellent!"
        elif self.score >= 1000:
            return "🥈 SKILLED - Great job!"
        elif self.score >= 500:
            return "🥉 GOOD - Well done!"
        else:
            return "📚 BEGINNER - Keep practicing!"
    
    def run(self):
        """Start the game."""
        self.root.mainloop()

# Create and run the game
if __name__ == "__main__":
    game = MemoryPuzzleGame()
    game.run()
