from time import sleep
from tkinter import Tk, Canvas
from PIL import Image, ImageTk
import cv2

CAMERA_RESOLUTION_WIDTH = 1920
CAMERA_RESOLUTION_HEIGHT = 1080

GUI_WIDTH = 1600

def getImageFromWebcam(camera: cv2.VideoCapture) -> PIL.Image.Image:
    ret, frame = camera.read()
    
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(frame.astype('uint8'), 'RGB')
    else:
        raise Exception("Failed to get image from the webcam.")

def createCrosshair(canvas: tkinter.Canvas, 
                    coordinates: tuple, 
                    circle_radius: int = 5, 
                    line_length: int = 7,
                    color: str = "red") -> tuple:
    x, y = coordinates
    object_ids = list()
    object_ids.append(canvas.create_oval((x - circle_radius, y - circle_radius, x + circle_radius, y + circle_radius), outline=color))
    
    object_ids.append(canvas.create_line((x - circle_radius, y, x - circle_radius - line_length, y), fill=color))
    object_ids.append(canvas.create_line((x + circle_radius, y, x + circle_radius + line_length + 1, y), fill=color))
    object_ids.append(canvas.create_line((x, y - circle_radius, x, y - circle_radius - line_length), fill=color))
    object_ids.append(canvas.create_line((x, y + circle_radius, x, y + circle_radius + line_length + 1), fill=color))

    return tuple(object_ids)

def deleteListedCanvasWidgets(canvas: tkinter.Canvas, id_list: tuple) -> None:
    for object_id in id_list:
        canvas.delete(object_id)

def replaceCrosshairEvent(event: tkinter.Event, canvas: tkinter.Canvas) -> None:
    if not hasattr(replaceCrosshairEvent, "currentCrosshairIds"):
        replaceCrosshairEvent.currentCrosshairIds = tuple()

    deleteListedCanvasWidgets(canvas, replaceCrosshairEvent.currentCrosshairIds)
    replaceCrosshairEvent.currentCrosshairCoordinates = (event.x, event.y)
    replaceCrosshairEvent.currentCrosshairIds = createCrosshair(canvas, (event.x, event.y)) 

if __name__ == "__main__":
    gui_resize_fraction = CAMERA_RESOLUTION_WIDTH/GUI_WIDTH
    gui_height = int((CAMERA_RESOLUTION_HEIGHT/CAMERA_RESOLUTION_WIDTH)*GUI_WIDTH)

    # Initialize webcam and fix resolution
    cam = cv2.VideoCapture(0)
    cam.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_RESOLUTION_WIDTH)
    cam.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_RESOLUTION_HEIGHT)
    
    # Initialize the tkinter interface
    tk = Tk()
    tk.title("LED indexing tool")
    tk.resizable(False, False)
    canvas = Canvas(tk, 
                    width=GUI_WIDTH, 
                    height=gui_height)
    canvas.pack()
    tk.bind("<Button>", lambda event: replaceCrosshairEvent(event, canvas))

    # Testing displaying the webcam and crosshair on the canvas
    image = getImageFromWebcam(cam)
    resized_image = ImageTk.PhotoImage(image.resize((GUI_WIDTH, gui_height)))
    canvas.create_image(0, 0, image=resized_image, anchor="nw")
    replaceCrosshairEvent.currentCrosshairIds = createCrosshair(canvas, (20, 30))
    replaceCrosshairEvent.currentCrosshairCoordinates = (20, 30)
    
    # Temporary debug loop so the window doesn't close
    print("Use Ctrl+c in the terminal to terminate the program.")
    while True:
        try:
            tk.update()
            tk.update_idletasks()
            sleep(1/30)
        except KeyboardInterrupt:
            print(" Exiting...")
            break

    cam.release() 
