from tkinter import *
root=Tk()
root.geometry("500x600")

# top frame
top_frame=Frame(root,bg="lightblue",height=100)
top_frame.pack(fill="x")


# bottom frame
botton_frame=Frame(root,bg="white")
botton_frame.pack(fill="both",expand=True)


# label
label=Label(top_frame,text="header section",bg="red",font=("Arial",20))
label.place(x=50,y=50)

Button(botton_frame,text="Button 1").pack(pady=20)
Button(botton_frame,text="Button 1").pack(pady=20)




root.mainloop()



from tkinter import *


def submit():
    print("python",python_var.get())
    print("java",java_var.get())


root=Tk()
root.geometry("400x300")
python_var=IntVar()
java_var=IntVar()

Checkbutton(root,text="python",font=("Arial",20),variable=python_var).pack()

Checkbutton(root,text="java",font=("Arial",20),variable=java_var).pack()


Button(root,text="submit",font=("Arial",20),command=submit).pack()





root.mainloop()