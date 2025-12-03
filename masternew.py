import tkinter as tk
from tkinter import ttk, LEFT, END, Text, Scrollbar
from PIL import Image, ImageTk
from tkinter.filedialog import askopenfilename
import cv2
import numpy as np
import time
import os
from keras.models import load_model

global fn, last_report_path
fn = ""
last_report_path = ""

root = tk.Tk()
root.configure(background="black")
root.geometry("1300x700")

w, h = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry("%dx%d+0+0" % (w, h))
root.title("Wilt Disease Detection")

# Background image
image2 = Image.open('z.jpg')
image2 = image2.resize((1360, 750))
background_image = ImageTk.PhotoImage(image2)
background_label = tk.Label(root, image=background_image)
background_label.image = background_image
background_label.place(x=40, y=70)

lbl = tk.Label(root, text="Wilt Disease Detection", font=('times', 35, 'bold italic'), width=60, height=1, bg="#152238", fg="white")
lbl.place(x=5, y=0)

frame_alpr = tk.LabelFrame(root, text=" ", width=220, height=420, bd=5, font=('times', 14, 'bold'), bg="#152238")
frame_alpr.grid(row=0, column=0, sticky='nw')
frame_alpr.place(x=15, y=170)

# Function to clear previous results
def clear_previous_results():
    for widget in root.winfo_children():
        if isinstance(widget, tk.Label) and widget not in [background_label, lbl]:
            widget.destroy()

def update_label(str_T):
    clear_previous_results()
    result_label = tk.Label(root, text=str_T, width=50, font=("bold", 20), bg='bisque2', fg='black')
    result_label.place(x=310, y=420)

def test_model_proc(fn):
    global last_report_path
    if fn != "":
        IMAGE_SIZE = 64
        model = load_model('wilt_model.h5', compile=False)
        
        img = Image.open(fn).resize((IMAGE_SIZE, IMAGE_SIZE))
        img = np.array(img).reshape(1, IMAGE_SIZE, IMAGE_SIZE, 3).astype('float32') / 255.0

        prediction = model.predict(img)
        wilt = np.argmax(prediction)

        disease_dict = {
            0: "Disease: Stem Bleeding\nPrecaution: Apply fungicides and prune infected stems.",
            1: "Disease: Stripe Canker\nPrecaution: Use resistant varieties and maintain proper field drainage.",
            2: "Disease: Rough Bark\nPrecaution: Regularly monitor and remove infected parts.",
            3: "Disease: Brown Spots\nPrecaution: Spray recommended fungicides and ensure proper nutrition."
        }
        
        result = disease_dict.get(wilt, "Unknown Disease")
        last_report_path = save_report(fn, result)  # Save report and store the path
        return result

def save_report(filename, result):
    report_folder = "reports"
    if not os.path.exists(report_folder):
        os.makedirs(report_folder)
    
    report_path = os.path.join(report_folder, f"report_{int(time.time())}.txt")
    with open(report_path, "w") as file:
        file.write(f"Image: {filename}\n\nResult:\n{result}\n")
    
    return report_path  # Return report path for later retrieval

def test_model():
    global fn
    if fn:
        update_label("Model Testing Start...")
        start = time.time()
        result = test_model_proc(fn)
        execution_time = "Execution Time: {:.4f} seconds".format(time.time() - start)
        update_label(f"Image Testing Completed.\n{result}\n{execution_time}")
        fn = ""
    else:
        update_label("Please Select an Image for Prediction.")

def openimage():
    global fn
    fileName = askopenfilename(title='Select image for analysis', filetypes=[("all files", "*.*")])
    if fileName:
        fn = fileName
        clear_previous_results()  # Clear previous images and results

        img = Image.open(fn).resize((200, 200))
        imgtk = ImageTk.PhotoImage(img)
        img_label = tk.Label(root, text='Original', font=('times new roman', 20, 'bold'), image=imgtk, compound='bottom', height=250, width=250)
        img_label.image = imgtk
        img_label.place(x=300, y=100)

def convert_grey():
    global fn    
    IMAGE_SIZE=200
    
    img = Image.open(fn)
    img = img.resize((IMAGE_SIZE,200))
    img = np.array(img)
    
    x1 = int(img.shape[0])
    y1 = int(img.shape[1])

    gs = cv2.cvtColor(cv2.imread(fn, 1), cv2.COLOR_RGB2GRAY)
    gs = cv2.resize(gs, (x1, y1))

    retval, threshold = cv2.threshold(gs, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    im = Image.fromarray(gs)
    imgtk = ImageTk.PhotoImage(image=im)

    img2 = tk.Label(root,text='Gray',font=('times new roman', 20 ,'bold'), image=imgtk,compound='bottom', height=250, width=250,bg='white')
    img2.image = imgtk
    img2.place(x=580, y=100)

    im = Image.fromarray(threshold)
    imgtk = ImageTk.PhotoImage(image=im)

    img3 = tk.Label(root,text='Binary',font=('times new roman', 20 ,'bold'), image=imgtk,compound='bottom', height=250, width=250)
    img3.image = imgtk
    img3.place(x=880, y=100)

def show_report():
    global last_report_path
    if last_report_path and os.path.exists(last_report_path):
        with open(last_report_path, "r") as file:
            report_content = file.read()

        # Creating a new window to show the report
        report_window = tk.Toplevel(root)
        report_window.title("Generated Report")
        report_window.geometry("600x400")

        text_area = Text(report_window, wrap="word", font=("Arial", 12))
        text_area.pack(expand=True, fill="both", padx=10, pady=10)

        scrollbar = Scrollbar(text_area)
        scrollbar.pack(side="right", fill="y")
        text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text_area.yview)

        text_area.insert("1.0", report_content)
        text_area.config(state="disabled")  # Make text area read-only
    else:
        update_label("No report generated yet!")

def window():
    root.destroy()

# Buttons
button1 = tk.Button(frame_alpr, text="Select Image", command=openimage, width=15, height=1, font=('times', 15, 'bold'), bg="white", fg="darkblue")
button1.place(x=10, y=50)

button2 = tk.Button(frame_alpr, text="Image Preprocess", command=convert_grey, width=15, height=1, font=('times', 15, 'bold'), bg="white", fg="darkblue")
button2.place(x=10, y=120)

button4 = tk.Button(frame_alpr, text="CNN Prediction", command=test_model, width=15, height=1, bg="white", fg="darkblue", font=('times', 15, 'bold'))
button4.place(x=10, y=190)

button5 = tk.Button(frame_alpr, text="Show Report", command=show_report, width=15, height=1, bg="white", fg="darkblue", font=('times', 15, 'bold'))
button5.place(x=10, y=260)

exit = tk.Button(frame_alpr, text="Exit", command=window, width=15, height=1, font=('times', 15, 'bold'), bg="white", fg="black")
exit.place(x=10, y=330)

root.mainloop()
