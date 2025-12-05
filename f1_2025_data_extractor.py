"""
F1 2025 Season Data Extractor (RaulGarciaMx)
A comprehensive tool to extract qualifying, race, and sprint data from the 2025 F1 season
with circuit information and CSV export functionality.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import fastf1
import pandas as pd
from datetime import datetime
import os
import threading

# Enable FastF1 cache for better performance
fastf1.Cache.enable_cache('f1_cache')


class F1DataExtractor:
    def __init__(self, root):
        self.root = root
        self.root.title("F1 2025 Season Data Extractor")
        self.root.geometry("900x700")
        self.root.resizable(False, False)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # 2025 F1 Calendar with sprint weekend indicators
        self.races_2025 = [
            {"round": 1, "name": "Australian Grand Prix", "location": "Melbourne", "sprint": False},
            {"round": 2, "name": "Chinese Grand Prix", "location": "Shanghai", "sprint": True},
            {"round": 3, "name": "Japanese Grand Prix", "location": "Suzuka", "sprint": False},
            {"round": 4, "name": "Bahrain Grand Prix", "location": "Sakhir", "sprint": False},
            {"round": 5, "name": "Saudi Arabian Grand Prix", "location": "Jeddah", "sprint": False},
            {"round": 6, "name": "Miami Grand Prix", "location": "Miami", "sprint": True},
            {"round": 7, "name": "Emilia Romagna Grand Prix", "location": "Imola", "sprint": False},
            {"round": 8, "name": "Monaco Grand Prix", "location": "Monaco", "sprint": False},
            {"round": 9, "name": "Spanish Grand Prix", "location": "Barcelona", "sprint": False},
            {"round": 10, "name": "Canadian Grand Prix", "location": "Montreal", "sprint": False},
            {"round": 11, "name": "Austrian Grand Prix", "location": "Spielberg", "sprint": True},
            {"round": 12, "name": "British Grand Prix", "location": "Silverstone", "sprint": False},
            {"round": 13, "name": "Belgian Grand Prix", "location": "Spa-Francorchamps", "sprint": False},
            {"round": 14, "name": "Hungarian Grand Prix", "location": "Budapest", "sprint": False},
            {"round": 15, "name": "Dutch Grand Prix", "location": "Zandvoort", "sprint": False},
            {"round": 16, "name": "Italian Grand Prix", "location": "Monza", "sprint": False},
            {"round": 17, "name": "Azerbaijan Grand Prix", "location": "Baku", "sprint": False},
            {"round": 18, "name": "Singapore Grand Prix", "location": "Singapore", "sprint": False},
            {"round": 19, "name": "United States Grand Prix", "location": "Austin", "sprint": True},
            {"round": 20, "name": "Mexico City Grand Prix", "location": "Mexico City", "sprint": False},
            {"round": 21, "name": "São Paulo Grand Prix", "location": "São Paulo", "sprint": True},
            {"round": 22, "name": "Las Vegas Grand Prix", "location": "Las Vegas", "sprint": False},
            {"round": 23, "name": "Qatar Grand Prix", "location": "Lusail", "sprint": True},
            {"round": 24, "name": "Abu Dhabi Grand Prix", "location": "Yas Marina", "sprint": False}
        ]
        
        self.selected_race = None
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#E10600", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        header_label = tk.Label(
            header_frame,
            text="🏎️ F1 2025 SEASON DATA EXTRACTOR",
            font=("Arial", 20, "bold"),
            bg="#E10600",
            fg="white"
        )
        header_label.pack(pady=15)
        
        # Main container
        main_frame = tk.Frame(self.root, bg="#F5F5F5")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Race Selection Section
        selection_frame = tk.LabelFrame(
            main_frame,
            text="📍 Select Grand Prix",
            font=("Arial", 12, "bold"),
            bg="#F5F5F5",
            fg="#15151E"
        )
        selection_frame.pack(fill="x", pady=(0, 15))
        
        # Race dropdown
        race_frame = tk.Frame(selection_frame, bg="#F5F5F5")
        race_frame.pack(fill="x", padx=15, pady=15)
        
        tk.Label(
            race_frame,
            text="Grand Prix:",
            font=("Arial", 10, "bold"),
            bg="#F5F5F5"
        ).pack(side="left", padx=(0, 10))
        
        self.race_var = tk.StringVar()
        self.race_combo = ttk.Combobox(
            race_frame,
            textvariable=self.race_var,
            values=[f"Round {r['round']}: {r['name']} ({r['location']})" + 
                   (" - SPRINT WEEKEND" if r['sprint'] else "") 
                   for r in self.races_2025],
            state="readonly",
            width=60,
            font=("Arial", 10)
        )
        self.race_combo.pack(side="left", padx=(0, 10))
        self.race_combo.bind("<<ComboboxSelected>>", self.on_race_selected)
        
        # Load Data Button
        self.load_btn = tk.Button(
            race_frame,
            text="📥 Load Data",
            font=("Arial", 10, "bold"),
            bg="#00D2BE",
            fg="white",
            command=self.load_race_data,
            cursor="hand2",
            relief="flat",
            padx=15,
            pady=5
        )
        self.load_btn.pack(side="left")
        
        # Circuit Info Section
        info_frame = tk.LabelFrame(
            main_frame,
            text="🏁 Circuit Information",
            font=("Arial", 12, "bold"),
            bg="#F5F5F5",
            fg="#15151E"
        )
        info_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        self.info_text = scrolledtext.ScrolledText(
            info_frame,
            height=8,
            font=("Courier New", 9),
            bg="white",
            fg="#15151E",
            wrap=tk.WORD
        )
        self.info_text.pack(fill="both", expand=True, padx=15, pady=15)
        self.info_text.insert("1.0", "Select a Grand Prix to view circuit information...")
        self.info_text.config(state="disabled")
        
        # Status Section
        status_frame = tk.LabelFrame(
            main_frame,
            text="📊 Data Status & Export",
            font=("Arial", 12, "bold"),
            bg="#F5F5F5",
            fg="#15151E"
        )
        status_frame.pack(fill="both", expand=True)
        
        self.status_text = scrolledtext.ScrolledText(
            status_frame,
            height=10,
            font=("Courier New", 9),
            bg="#15151E",
            fg="#00D2BE",
            wrap=tk.WORD
        )
        self.status_text.pack(fill="both", expand=True, padx=15, pady=15)
        self.log_status("Ready to extract F1 2025 data...")
        
        # Footer with export info
        footer_frame = tk.Frame(main_frame, bg="#F5F5F5")
        footer_frame.pack(fill="x", pady=(10, 0))
        
        footer_label = tk.Label(
            footer_frame,
            text="💾 All data will be exported to CSV files in the 'f1_2025_data' folder",
            font=("Arial", 9, "italic"),
            bg="#F5F5F5",
            fg="#666666"
        )
        footer_label.pack()
        
    def on_race_selected(self, event):
        """Handle race selection"""
        selection = self.race_var.get()
        round_num = int(selection.split(":")[0].replace("Round ", ""))
        self.selected_race = next(r for r in self.races_2025 if r['round'] == round_num)
        self.display_circuit_info()
        
    def display_circuit_info(self):
        """Display circuit information for selected race"""
        if not self.selected_race:
            return
            
        self.info_text.config(state="normal")
        self.info_text.delete("1.0", tk.END)
        
        try:
            # Load event data
            event = fastf1.get_event(2025, self.selected_race['round'])
            
            info = f"""
╔══════════════════════════════════════════════════════════════════════╗
║  {self.selected_race['name'].upper().center(68)}  ║
╚══════════════════════════════════════════════════════════════════════╝

📍 Location:          {event.Location}
🏟️  Circuit:           {event.OfficialEventName}
🌍 Country:           {event.Country}

📅 Event Date:        {event.EventDate.strftime('%B %d, %Y') if pd.notna(event.EventDate) else 'N/A'}
🏁 Race Date:         {event.Session5Date.strftime('%B %d, %Y') if pd.notna(event.Session5Date) else 'N/A'}

⚡ Weekend Type:      {'SPRINT WEEKEND' if self.selected_race['sprint'] else 'STANDARD WEEKEND'}
🎪 Event Format:      {event.EventFormat}

📋 Available Sessions:
"""
            
            # List sessions
            if event.Session1 and pd.notna(event.Session1Date):
                info += f"   • {event.Session1}: {event.Session1Date.strftime('%b %d, %H:%M')}\n"
            if event.Session2 and pd.notna(event.Session2Date):
                info += f"   • {event.Session2}: {event.Session2Date.strftime('%b %d, %H:%M')}\n"
            if event.Session3 and pd.notna(event.Session3Date):
                info += f"   • {event.Session3}: {event.Session3Date.strftime('%b %d, %H:%M')}\n"
            if event.Session4 and pd.notna(event.Session4Date):
                info += f"   • {event.Session4}: {event.Session4Date.strftime('%b %d, %H:%M')}\n"
            if event.Session5 and pd.notna(event.Session5Date):
                info += f"   • {event.Session5}: {event.Session5Date.strftime('%b %d, %H:%M')}\n"
            
            self.info_text.insert("1.0", info)
            self.log_status(f"Circuit info loaded for {self.selected_race['name']}")
            
        except Exception as e:
            self.info_text.insert("1.0", f"Circuit information not yet available.\nError: {str(e)}")
            self.log_status(f"⚠️  Could not load circuit info: {str(e)}")
            
        self.info_text.config(state="disabled")
        
    def log_status(self, message):
        """Add message to status log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.status_text.see(tk.END)
        self.root.update()
        
    def load_race_data(self):
        """Load race data in a separate thread"""
        if not self.selected_race:
            messagebox.showwarning("No Selection", "Please select a Grand Prix first!")
            return
            
        # Disable button during loading
        self.load_btn.config(state="disabled", text="Loading...")
        
        # Run in thread to prevent GUI freezing
        thread = threading.Thread(target=self.fetch_and_export_data)
        thread.start()
        
    def fetch_and_export_data(self):
        """Fetch race data and export to CSV"""
        try:
            race_info = self.selected_race
            year = 2025
            round_num = race_info['round']
            
            self.log_status(f"🔄 Loading data for {race_info['name']}...")
            
            # Create output directory
            output_dir = "f1_2025_data"
            os.makedirs(output_dir, exist_ok=True)
            
            race_folder = os.path.join(output_dir, f"Round{round_num:02d}_{race_info['location'].replace(' ', '_')}")
            os.makedirs(race_folder, exist_ok=True)
            
            exported_files = []
            
            # Load event
            event = fastf1.get_event(year, round_num)
            is_sprint = self.selected_race['sprint']
            
            # Export Qualifying Results
            try:
                self.log_status("📊 Loading Qualifying results...")
                quali_session = fastf1.get_session(year, round_num, 'Q')
                quali_session.load()
                
                quali_results = quali_session.results
                quali_filename = os.path.join(race_folder, f"{race_info['location']}_Qualifying.csv")
                quali_results.to_csv(quali_filename, index=False)
                exported_files.append(f"✅ Qualifying: {quali_filename}")
                self.log_status(f"   ✓ Qualifying data exported")
                
            except Exception as e:
                self.log_status(f"   ⚠️  Qualifying data unavailable: {str(e)}")
            
            # Export Sprint Qualifying (if sprint weekend)
            if is_sprint:
                try:
                    self.log_status("📊 Loading Sprint Qualifying results...")
                    sprint_quali = fastf1.get_session(year, round_num, 'SQ')
                    sprint_quali.load()
                    
                    sq_results = sprint_quali.results
                    sq_filename = os.path.join(race_folder, f"{race_info['location']}_Sprint_Qualifying.csv")
                    sq_results.to_csv(sq_filename, index=False)
                    exported_files.append(f"✅ Sprint Qualifying: {sq_filename}")
                    self.log_status(f"   ✓ Sprint Qualifying data exported")
                    
                except Exception as e:
                    self.log_status(f"   ⚠️  Sprint Qualifying data unavailable: {str(e)}")
            
            # Export Sprint Race (if sprint weekend)
            if is_sprint:
                try:
                    self.log_status("📊 Loading Sprint Race results...")
                    sprint_race = fastf1.get_session(year, round_num, 'S')
                    sprint_race.load()
                    
                    sprint_results = sprint_race.results
                    sprint_filename = os.path.join(race_folder, f"{race_info['location']}_Sprint_Race.csv")
                    sprint_results.to_csv(sprint_filename, index=False)
                    exported_files.append(f"✅ Sprint Race: {sprint_filename}")
                    self.log_status(f"   ✓ Sprint Race data exported")
                    
                except Exception as e:
                    self.log_status(f"   ⚠️  Sprint Race data unavailable: {str(e)}")
            
            # Export Race Results
            try:
                self.log_status("📊 Loading Race results...")
                race_session = fastf1.get_session(year, round_num, 'R')
                race_session.load()
                
                race_results = race_session.results
                race_filename = os.path.join(race_folder, f"{race_info['location']}_Race.csv")
                race_results.to_csv(race_filename, index=False)
                exported_files.append(f"✅ Race: {race_filename}")
                self.log_status(f"   ✓ Race data exported")
                
            except Exception as e:
                self.log_status(f"   ⚠️  Race data unavailable: {str(e)}")
            
            # Summary
            self.log_status("\n" + "="*70)
            self.log_status(f"🎉 Data extraction complete for {race_info['name']}!")
            self.log_status(f"📁 Files saved to: {race_folder}")
            self.log_status("\n📄 Exported files:")
            for file_info in exported_files:
                self.log_status(f"   {file_info}")
            self.log_status("="*70 + "\n")
            
            # Show success message
            self.root.after(0, lambda: messagebox.showinfo(
                "Success",
                f"Data extracted successfully!\n\n{len(exported_files)} file(s) exported to:\n{race_folder}"
            ))
            
        except Exception as e:
            error_msg = f"❌ Error loading data: {str(e)}"
            self.log_status(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
            
        finally:
            # Re-enable button
            self.root.after(0, lambda: self.load_btn.config(state="normal", text="📥 Load Data"))


def main():
    root = tk.Tk()
    app = F1DataExtractor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
