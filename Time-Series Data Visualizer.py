import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd
import seaborn as sns
from pandas.plotting import register_matplotlib_converters
register_matplotlib_converters()

class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("My Weather App")
        self.geometry("800x600")

        self.df = None

        self.control_frame = ttk.Frame(self)
        self.control_frame.pack(side=tk.TOP, fill=tk.X, padx = 10, pady = 10)

        self.plot_frame = tk.Frame(self)
        self.plot_frame.pack(side = tk.BOTTOM, fill = tk.BOTH, expand = True)

        self.load_button = ttk.Button(self.control_frame, text= "Load CSV File", command=self.load_data)
        self.load_button.pack(side = tk.LEFT, padx = 5)

        ttk.Label(self.control_frame, text="Select Variable").pack( side=tk.LEFT, padx=5)
        self.combo_box = ttk.Combobox(self.control_frame, state= "readonly")
        self.combo_box.pack(side = tk.LEFT, padx=5)

        ttk.Label(self.control_frame, text="Select Plot Type").pack(side=tk.LEFT, padx=5)
        self.plot_type = ttk.Combobox(self.control_frame, state="readonly", values=["Line Plot(Daily Mean)", "Heat Map (Month vs Hour)"])
        self.plot_type.pack(side=tk.LEFT, padx = 5)
        self.plot_type.current(0)
        
        self.plot_button = ttk.Button(self.control_frame, text="Plot", state="disabled", command=self.generate_plot)
        self.plot_button.pack(side=tk.LEFT, padx = 5)

        self.fig, self.ax = plt.subplots(figsize=(10, 7))
        self.canvas = FigureCanvasTkAgg(self.fig, self.plot_frame)
        self.canvas.get_tk_widget().pack(fill = tk.BOTH, expand=True)

    def load_data(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        try:
            self.df = pd.read_csv(file_path)
            self.df.iloc[:, 0] = pd.to_datetime(self.df.iloc[:, 0], utc = True)
            self.df = self.df.set_index(self.df.iloc[:, 0])

            self.numeric_columns =self.df.select_dtypes(include=[np.number]).columns.tolist()

            self.combo_box['values'] = self.numeric_columns
            self.combo_box.current(0)
            self.plot_button['state'] = 'normal'

            messagebox.showinfo("Success", f"Successfully Loaded {file_path}")

        except Exception as e:
            messagebox.showerror("Error",f"Failed to load or process data:\n{e}")

    def generate_plot(self):
        selected_variable = self.combo_box.get()
        selected_plot_type = self.plot_type.get()

        if not selected_variable or not selected_plot_type:
            print("Please select both variable and plot type.")
            return
        
        self.canvas.get_tk_widget().destroy()

        self.fig, self.ax = plt.subplots(figsize=(10, 7))

        try:
            if selected_plot_type == "Line Plot(Daily Mean)":
                self.plot_line(selected_variable)
            elif selected_plot_type == "Heat Map (Month vs Hour)":
                self.plot_heatmap(selected_variable)
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate plot.\n{e}")

        self.canvas = FigureCanvasTkAgg(self.fig, master = self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas.draw()

    def plot_line(self, column_name):
        daily_data = self.df[column_name].resample('D').mean()
        self.ax.plot(daily_data.index, daily_data.values, label = f"Daily Mean {column_name}")
        self.ax.set_xlabel("Date")
        self.ax.set_ylabel(column_name)
        self.ax.legend()
        self.ax.grid(True)
        self.ax.set_title(f"Daily Mean {column_name} (2006-2016)")
        self.fig.autofmt_xdate()


    def plot_heatmap(self, column_name):

        df_hm = self.df.copy()
        df_hm['Month'] = df_hm.index.month
        df_hm['Hour'] = df_hm.index.hour

        pivot_table = pd.pivot_table(df_hm, index='Month', columns='Hour', values=column_name, aggfunc='mean')

        sns.heatmap(pivot_table, ax=self.ax, cmap='YlOrRd', annot=False)
        self.ax.set_title(f"Average {column_name} by Month and Hour (2006-2016)")
        self.ax.set_xlabel("Hour of Day")
        self.ax.set_ylabel("Month")
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        self.ax.set_yticklabels(month_names, rotation=0)


if __name__=="__main__":
    app = WeatherApp()
    app.mainloop()