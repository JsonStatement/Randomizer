import ctypes  # Для виправлення розмиття тексту (High-DPI Fix)

from tkinter import *
from tkinter.ttk import Checkbutton
from tkinter import scrolledtext

from tkinter import * 
from tkinter import ttk

from UI_constants import *
from UI_helpers import *
from logicNLP import init_sentence_pattern

# Ініціалізація патернів для речень (з endings.txt та abbreviations.txt)
init_sentence_pattern()

# --- ВИПРАВЛЕННЯ МАСШТАБУВАННЯ (High-DPI Fix) ---
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass
# ------------------------------------------------

EXPANDED_WINDOW_SIZE = (1450, 920)

window = Tk()
window.title("Natural Language Processing")
window.minsize(EXPANDED_WINDOW_SIZE[0], EXPANDED_WINDOW_SIZE[1])
window.resizable(True, True)

textFrame = None
textWidget = None
timeWidget = None 

controlsFrame = None
commonOptionsFrame = None
fileOptionsFrame = None
folderOptionsFrame = None

isShowingTextChangesVar = None
isShowingTextChangesWidget = None

workModeVar = None
strategyWidget = None
strategyVar = None
globalOptionsWidget = None
globalOptionsVar = None
localOptionsWidget = None
localOptionsVar = None

cycleNumberWidget = None
cycleNumberWidgetInput = None
windowWidget = None
windowWidgetInput = None
stepWidget = None
stepWidgetInput = None

spaceVar = None
spaceWidget = None
abbreviationsVar = None
abbreviationsWidget = None

def makeTextView():
    global textFrame
    textFrame = Frame(window, highlightbackground="lightgrey", highlightthickness=2)
    textFrame.pack(side=LEFT, fill=BOTH, expand=True, padx=10, pady=10)

    global textWidget
    # Трохи вужче поле тексту, щоб правий блок параметрів не стискався
    textWidget = scrolledtext.ScrolledText(textFrame, width=48)
    textWidget.pack(side=LEFT, fill=BOTH, expand=True)
    # Explicit paste bindings for Windows shortcuts.
    textWidget.bind("<Control-v>", lambda e: textWidget.event_generate("<<Paste>>"))
    textWidget.bind("<Control-V>", lambda e: textWidget.event_generate("<<Paste>>"))
    textWidget.bind("<Shift-Insert>", lambda e: textWidget.event_generate("<<Paste>>"))

def makeButtonStart(frame):
    btnStart = Button(
        frame, 
        text=START, 
        command=start(
            textWidget,
            isShowingTextChangesVar,
            timeWidget, 
            workModeVar, 
            strategyVar, 
            globalOptionsVar, 
            localOptionsVar, 
            cycleNumberWidgetInput, 
            windowWidgetInput, 
            stepWidgetInput,
            spaceVar,
            abbreviationsVar
            )
        )
    btnStart.pack(side=TOP, fill=X, pady=4)

def makeFileOptionsView(frame):
    global fileOptionsFrame
    fileOptionsFrame = ttk.Frame(frame)
    fileOptionsFrame.pack(side=TOP, fill=X, pady=4)

    btnDel = Button(fileOptionsFrame, text=DELETE, command=lambda: textWidget.delete("0.0", END))
    btnDel.pack(side=LEFT, fill=X, expand=True)

    btnOpen = Button(fileOptionsFrame, text=OPEN_FILE, command=open_file(textWidget, isShowingTextChangesVar))
    btnOpen.pack(side=LEFT, fill=X, expand=True)
    
    btnSave = Button(fileOptionsFrame, text=SAVE_AS, command=save_file)
    btnSave.pack(side=LEFT, fill=X, expand=True)

def makeFolderOptionsView(frame):
    global folderOptionsFrame
    folderOptionsFrame = ttk.Frame(frame)
    folderOptionsFrame.pack(side=TOP, fill=X, pady=4)

    btnOpenFolder = Button(folderOptionsFrame, text=OPEN_FOLDER, command=open_folder)
    btnOpenFolder.pack(side=LEFT, fill=X, expand=True)
    
    btnOpenOutput = Button(folderOptionsFrame, text=OPEN_OUTPUT, command=open_output_folder)
    btnOpenOutput.pack(side=LEFT, fill=X, expand=True)

def makeOptionWidget(frame, description, options, callback=None) -> (Frame, StringVar):
    frame = ttk.Frame(frame)
    frame.pack(side=TOP, fill=X, pady=4)

    # Вертикальне компонування для надійної роботи на High-DPI
    label = Label(frame, text=description, anchor='w')
    label.pack(side=TOP, anchor='w')

    variable = StringVar()
    variable.set(options[0]) # default value

    widget = OptionMenu(frame, variable, *options, command=callback)
    widget.config(width=20)
    widget.pack(side=TOP, fill=X, expand=True)

    return (frame, variable)

def makeTextInputWidget(frame, description):
    frame = ttk.Frame(frame)
    frame.pack(side=TOP, fill=X, pady=4)

    # Вертикальне компонування для надійної роботи на High-DPI
    label = Label(frame, text=description, anchor='w')
    label.pack(side=TOP, anchor='w')

    input = Entry(frame)
    input.pack(side=TOP, fill=X)

    return frame, input

def makeCheckWidget(frame, text, defaultValue=False, callback=None) -> (BooleanVar, Checkbutton):
    frame = ttk.Frame(frame)
    frame.pack(side=TOP, fill=X, pady=4)
    
    var = BooleanVar()
    var.set(defaultValue)

    widget = Checkbutton(frame, text=text, variable=var, command=callback)
    widget.pack(side=LEFT)
    
    return (var, widget)

def makeCommonOptionsView(frame):
    global commonOptionsFrame
    commonOptionsFrame = ttk.Frame(frame)
    commonOptionsFrame.pack(side=TOP, fill=X, pady=4)

    global isShowingTextChangesVar
    global isShowingTextChangesWidget
    isShowingTextChangesVar, isShowingTextChangesWidget = makeCheckWidget(
        commonOptionsFrame, text=SHOW_TEXT_CHANGES, defaultValue=True, callback=configureShowingTextChanges
    )

    global workModeWidget
    global workModeVar
    workModeWidget, workModeVar = makeOptionWidget(commonOptionsFrame, description=WORK_MODE, options=WORK_MODE_OPTIONS, callback=workModeCallback)

    # Include Spaces
    global spaceVar
    global spaceWidget
    spaceVar, spaceWidget = makeCheckWidget(commonOptionsFrame, text=INCLUDE_SPACES, defaultValue=False)

    # Use Abbreviations (для коректного поділу речень)
    global abbreviationsVar
    global abbreviationsWidget
    abbreviationsVar, abbreviationsWidget = makeCheckWidget(commonOptionsFrame, text=USE_ABBREVIATIONS, defaultValue=True)

    # Strategy configuration
    global strategyWidget
    global strategyVar
    global globalOptionsWidget
    global globalOptionsVar
    global localOptionsWidget
    global localOptionsVar
    
    strategyWidget, strategyVar = makeOptionWidget(commonOptionsFrame, description=STRATEGY, options=STRATEGY_OPTIONS, callback=strategyWidgetCallback)

    globalOptionsWidget, globalOptionsVar = makeOptionWidget(
        commonOptionsFrame,
        description=RANDOMISATION_TYPE,
        options=GLOBAL_OPTIONS,
        callback=updateSpaceControlState
    )

    localOptionsWidget, localOptionsVar = makeOptionWidget(
        commonOptionsFrame,
        description=RANDOMISATION_TYPE,
        options=LOCAL_OPTIONS,
        callback=updateSpaceControlState
    )
    localOptionsWidget.pack_forget()

    # Shuffling configuration
    global cycleNumberWidget, cycleNumberWidgetInput
    global windowWidget, windowWidgetInput
    global stepWidget, stepWidgetInput
    cycleNumberWidget, cycleNumberWidgetInput = makeTextInputWidget(commonOptionsFrame, description=CYCLE_NUMBER)
    windowWidget, windowWidgetInput = makeTextInputWidget(commonOptionsFrame, description=WINDOW)
    stepWidget, stepWidgetInput = makeTextInputWidget(commonOptionsFrame, description=STEP)
    
    windowWidget.pack_forget()
    stepWidget.pack_forget()
    updateSpaceControlState()

def updateSpaceControlState(_selection=None):
    """Include spaces is meaningful only for symbol modes."""
    if not all([spaceWidget, spaceVar, strategyVar, globalOptionsVar, localOptionsVar]):
        return

    is_symbol_mode = False
    if strategyVar.get() == GLOBAL and globalOptionsVar.get() == SYMBOLS:
        is_symbol_mode = True
    elif strategyVar.get() == LOCAL and localOptionsVar.get() in (SYMBOL_1, SYMBOL_2):
        is_symbol_mode = True

    if is_symbol_mode:
        spaceWidget.config(state="normal")
    else:
        spaceVar.set(False)
        spaceWidget.config(state="disabled")

def workModeCallback(selection):
    if selection == FILE:
        folderOptionsFrame.pack_forget()
        fileOptionsFrame.pack(after=commonOptionsFrame, side=TOP, fill=X, pady=4)
        isShowingTextChangesWidget.config(state="normal")
        configureShowingTextChanges()
    else:
        fileOptionsFrame.pack_forget()
        folderOptionsFrame.pack(after=commonOptionsFrame, side=TOP, fill=X, pady=4)
        isShowingTextChangesVar.set(False)
        isShowingTextChangesWidget.config(state="disabled")
        configureShowingTextChanges()

def strategyWidgetCallback(selection):
    if selection == GLOBAL:
        localOptionsWidget.pack_forget()
        globalOptionsWidget.pack(after=strategyWidget, side=TOP, fill=X, pady=4)

        windowWidget.pack_forget()
        stepWidget.pack_forget()
    else:
        globalOptionsWidget.pack_forget()
        localOptionsWidget.pack(after=strategyWidget, side=TOP, fill=X, pady=4)
        windowWidget.pack(after=cycleNumberWidget, side=TOP, fill=X, pady=4)
        stepWidget.pack(after=windowWidget, side=TOP, fill=X, pady=4)
    updateSpaceControlState()

def makeTimeWidget(frame):
    global timeWidget
    timeWidget = Label(frame, text="Time: 0:00")
    timeWidget.pack(side=TOP)

def makeControlsView():
    global controlsFrame
    controlsFrame = Frame(window, width=420)
    controlsFrame.pack(side=LEFT, fill=Y, padx=10, pady=10)
    controlsFrame.pack_propagate(False)

    makeCommonOptionsView(controlsFrame)
    makeFileOptionsView(controlsFrame)
    
    makeFolderOptionsView(controlsFrame)
    folderOptionsFrame.pack_forget()

    makeTimeWidget(controlsFrame)
    makeButtonStart(controlsFrame)

def configureShowingTextChanges():
    # Keep panel position fixed on the left; toggle only preview state.
    textFrame.pack(side=LEFT, fill=BOTH, expand=True, padx=10, pady=10)
    if isShowingTextChangesVar.get():
        textWidget.config(state="normal", bg="white")
        if textWidget.get("1.0", "end-1c").strip() == "[Preview disabled]":
            textWidget.delete("1.0", END)
    else:
        textWidget.config(state="normal")
        textWidget.delete("1.0", END)
        textWidget.insert("1.0", "[Preview disabled]")
        textWidget.config(state="disabled", bg="#f0f0f0")

makeTextView()
makeControlsView()
configureShowingTextChanges()
