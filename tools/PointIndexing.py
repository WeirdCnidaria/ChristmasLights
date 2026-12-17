from time import sleep
from tkinter import Tk, Canvas
from PIL import Image, ImageTk
from pandas import read_csv, DataFrame
import cv2

NUMBER_OF_LEDS = 50

CAMERA_RESOLUTION_WIDTH = 1920
CAMERA_RESOLUTION_HEIGHT = 1080

GUI_WIDTH = 1600

CSV_DIR = "../data/points.csv"

class AppInfo():
    def __init__(self,
                 canvas: tkinter.Canvas,
                 camera: cv2.VideoCapture,
                 planeInfo: CoordinatePlane,
                 currentIndex: int = 0,
                 camera_resolution_width: int=CAMERA_RESOLUTION_WIDTH,
                 camera_resolution_height: int=CAMERA_RESOLUTION_HEIGHT,
                 gui_width: int=GUI_WIDTH,
                 gui_height: int=int((CAMERA_RESOLUTION_HEIGHT/CAMERA_RESOLUTION_WIDTH)*GUI_WIDTH),
                 gui_scale: int=CAMERA_RESOLUTION_WIDTH/GUI_WIDTH,
                 csv_dir: str=CSV_DIR,
                 number_of_leds: int=NUMBER_OF_LEDS) -> None:
        self.canvas = canvas
        self.camera = camera
        self.planeInfo = planeInfo
        self.camera_resolution_width = camera_resolution_width
        self.camera_resolution_height = camera_resolution_height
        self.gui_width = gui_width
        self.gui_height = gui_height
        self.gui_scale = gui_scale
        self.csv_dir = csv_dir
        self.number_of_leds = number_of_leds

        self.currentIndex = currentIndex

        self.currentCrosshairIds = tuple()
        self.currentCrosshairCoordinates = None

        self.image = None
        self.image_id = None

class CoordinatePlane():
    def __init__(self, orientations: tuple, axes: tuple) -> None:
        # "orientation" decides if the first coordinate is facing (l)eft or (r)ight 
        # or (u)p or (d)own
        # when looking at the coordinate plane "in front" of the camera. Examples:
        #
        #  ^ y
        #  |
        #  |
        # -+-------> x
        #  |
        # The first coordinate (x) is facing (r)ight, 
        # the second coordinate (y) is facing (u)p.
        #
        #          ^ z
        #          |
        # y        |
        # <--------+-
        #          |
        # The first coordinate (y) is facing (l)eft
        # the second coordinate (z) is facing (u)p.
        
        self.orientations = list()
        for orientation in orientations:
            if orientation == "r" or orientation == "u":
                self.orientations.append(1)
            elif orientation == "l" or orientation == "d":
                self.orientations.append(-1)
            else:
                raise ValueError(f"Unknown orientation value: {orientation}")
        self.orientations = tuple(self.orientations)

        # "axes" decides the what are the first and second axes of the plane
        # "in front" of the camera.
        
        self.axes = list()
        for axis in axes:
            if axis == "x":
                self.axes.append(0)
            elif axis == "y":
                self.axes.append(1)
            elif axis == "z":
                self.axes.append(2)
            else:
                raise ValueError(f"Unsupported axes value: {axis}")
        self.axes = tuple(self.axes)

def getImageFromWebcam(appInfo: AppInfo) -> PIL.Image.Image:
    ret, frame = appInfo.camera.read()
    
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return Image.fromarray(frame.astype('uint8'), 'RGB')
    else:
        raise OSError("Failed to get image from the webcam.")

def getNewImage(appInfo: AppInfo) -> None:
    if not appInfo.image_id is None:
        canvas.delete(appInfo.image_id)

    lightUpLed(appInfo)

    # Potentially add sleep(...) here if the LED lights up after the photo is already taken

    image = getImageFromWebcam(appInfo).resize((appInfo.gui_width, appInfo.gui_height))
    appInfo.image = ImageTk.PhotoImage(image)
    appInfo.image_id = appInfo.canvas.create_image(0, 0, image=appInfo.image, anchor="nw")

    # Detect the brightest LED, it may be a good idea to improve this function
    image = image.load()
    max_brightness = -1
    for y in range(appInfo.gui_height):
        for x in range(appInfo.gui_width):
            r, g, b = image[x, y]
            if r + g + b > max_brightness:
                max_brightness = r + g + b
                top_x = x
                top_y = y

    coords = (top_x, top_y)

    appInfo.currentCrosshairCoordinates = coords
    appInfo.currentCrosshairIds = createCrosshair(appInfo, coords)

def createCrosshair(appInfo: AppInfo, 
                    coordinates: tuple, 
                    circle_radius: int = 5, 
                    line_length: int = 7,
                    color: str = "red") -> tuple:
    x, y = coordinates
    object_ids = list()
    object_ids.append(appInfo.canvas.create_oval((x - circle_radius, y - circle_radius, x + circle_radius, y + circle_radius), outline=color))
    
    object_ids.append(appInfo.canvas.create_line((x - circle_radius, y, x - circle_radius - line_length, y), fill=color))
    object_ids.append(appInfo.canvas.create_line((x + circle_radius, y, x + circle_radius + line_length + 1, y), fill=color))
    object_ids.append(appInfo.canvas.create_line((x, y - circle_radius, x, y - circle_radius - line_length), fill=color))
    object_ids.append(appInfo.canvas.create_line((x, y + circle_radius, x, y + circle_radius + line_length + 1), fill=color))

    return tuple(object_ids)

def deleteListedCanvasWidgets(appInfo: AppInfo, id_list: tuple) -> None:
    for object_id in id_list:
        appInfo.canvas.delete(object_id)

def replaceCrosshairEvent(event: tkinter.Event, appInfo: AppInfo) -> None:
    deleteListedCanvasWidgets(appInfo, appInfo.currentCrosshairIds)
    appInfo.currentCrosshairCoordinates = (event.x, event.y)
    appInfo.currentCrosshairIds = createCrosshair(appInfo, (event.x, event.y)) 

def acceptPositionEvent(_: tkinter.Event, 
                        appInfo: AppInfo) -> None:
    x, y = appInfo.currentCrosshairCoordinates
    x *= appInfo.gui_scale
    y *= appInfo.gui_scale
    y = appInfo.camera_resolution_height - y

    try:
        points_csv = read_csv(appInfo.csv_dir)
    except FileNotFoundError:
        empty_list = [float("nan") for _ in range(appInfo.number_of_leds)]
        points_csv = DataFrame({"x": empty_list, "y": empty_list, "z": empty_list})

    if appInfo.currentIndex >= appInfo.number_of_leds:
        raise IndexError("Modified LED index out of bounds")

    points_csv.iloc[appInfo.currentIndex, appInfo.planeInfo.axes[0]] = x*appInfo.planeInfo.orientations[0]
    points_csv.iloc[appInfo.currentIndex, appInfo.planeInfo.axes[1]] = y*appInfo.planeInfo.orientations[1]
    
    print(points_csv) # TEMPORARY

    points_csv.to_csv(appInfo.csv_dir, index=False)
    appInfo.currentIndex += 1

    getNewImage(appInfo)

def lightUpLed(appInfo: AppInfo):
    pass # use appInfo.current_index

if __name__ == "__main__":
    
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
                    height=int((CAMERA_RESOLUTION_HEIGHT/CAMERA_RESOLUTION_WIDTH)*GUI_WIDTH))
    canvas.pack()
    tk.bind("<Button>", lambda event: replaceCrosshairEvent(event, appInfo))
    tk.bind("<Return>", lambda _: acceptPositionEvent(_, appInfo))
    tk.bind("r", lambda _: getNewImage(appInfo))

    # Testing displaying the webcam and crosshair on the canvas
    
    appInfo = AppInfo(canvas,
                      cam,
                      CoordinatePlane(("r", "u"), ("x", "z")))

    getNewImage(appInfo)
    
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
