from tkinter.filedialog import asksaveasfile, askopenfile, askdirectory, askopenfilename
from tkinter import *
from tkinter import messagebox
import os
import time
import threading
from logicNLP import *
from UI_constants import *
from pathlib import Path


FILENAME = ""
file_names_list = []
input_folder_path = ""
output_folder_path = ""


def open_folder():
    global file_names_list, input_folder_path, output_folder_path
    directory = askdirectory(title="Оберіть папку з файлами, які необхідно рандомізувати")
    if not directory:
        return
    if os.path.basename(directory).lower() == "_shuffled_output":
        messagebox.showerror("Input error", "Оберіть вхідну папку, а не _shuffled_output")
        return

    input_folder_path = directory
    output_folder_path = os.path.join(directory, "_shuffled_output")
    os.makedirs(output_folder_path, exist_ok=True)

    # Fast folder scan; process only text files in Program A
    file_names_list = []
    for root, dirs, files in os.walk(directory):
        # Never re-process generated output folder
        dirs[:] = [d for d in dirs if d.lower() != "_shuffled_output"]
        for name in files:
            if name.lower().endswith(".txt"):
                file_names_list.append(os.path.join(root, name))

    if not file_names_list:
        messagebox.showerror("Input error", "У вибраній папці немає .txt файлів")
    else:
        messagebox.showinfo(
            "Folder loaded",
            f"Знайдено {len(file_names_list)} .txt файлів\nРезультат збережеться в:\n{output_folder_path}"
        )


def open_output_folder():
    """Відкрити папку з результатами у файловому менеджері"""
    global output_folder_path
    if output_folder_path and os.path.exists(output_folder_path):
        os.startfile(output_folder_path)
    else:
        messagebox.showinfo("Info", "Спочатку виберіть вхідну папку та запустіть обробку")



def save_file():
    files = [('All Files', '*.*'),
             ('Python Files', '*.py'),
             ('Text Document', '*.txt')]
    try:
        file = asksaveasfile(filetypes=files, initialfile=FILENAME, defaultextension=".txt")
        # title = "Save the file", defaultextension = ".txt"
        file = open(file.name, 'w', encoding='utf8')
        file.write(text)
        file.close()
    except AttributeError:
        print('Error saving file. Try again!')
        
def preproc(textWidget, isShowingTextChangesVar):
    def preprocWrapped():
        files_ = [('All Files', '*.*'), 
            ('Python Files', '*.py'),
            ('Text Document', '*.txt')]
        file = askopenfile(mode='r', filetypes=files_, defaultextension=files_)
        text = file.read()

        text = text.translate({ord(c): " " for c in "--@#$%^&*()[]»{};:,/<>\\|`~-=_+"}).replace('"', ' ')
        text = text.replace("!"," ").replace("'","").replace("?"," ").lower()
        text = ' '.join(text.split())[3:]

        if isShowingTextChangesVar.get():
            textWidget.delete("0.0", END)
            textWidget.insert("0.0", text[0:20000])

        file.close()

        file = asksaveasfile(filetypes=files_, defaultextension = files_)
        try:
            file = open(file.name, 'w')
            file.write(text)
            file.close()
        except AttributeError as e:
            print(e)
    
    return preprocWrapped

def open_file(textWidget, isShowingTextChangesVar):
    def openFileWrapped():
        global text
        files = [('All Files', '*.*'), 
            ('Python Files', '*.py'),
            ('Text Document', '*.txt')]
        
        # Отримуємо шлях до файлу
        file_path = askopenfilename(filetypes=files, defaultextension=files)
        
        # Якщо користувач натиснув "Скасувати", нічого не робимо
        if not file_path:
            return

        #Перевірка розміру (20 МБ) ---
        limit_mb = 20
        limit_bytes = limit_mb * 1024 * 1024  # Переведення в байти
        
        try:
            file_size = os.path.getsize(file_path)
            
            if file_size > limit_bytes:
                # Розрахунок реального розміру для виводу
                actual_mb = file_size / (1024 * 1024)
                print(f"File is too large: {actual_mb:.2f} MB")
                
                # Виводимо повідомлення користувачу у текстове поле
                textWidget.delete("0.0", END)
                textWidget.insert("0.0", f"ERROR: File is too large!\nFile size: {actual_mb:.2f} MB\nLimit: {limit_mb} MB")
                return # Зупиняємо функцію, файл не читається
        except OSError:
            print("Could not access file to check size")
            return
        # -----------------------------------------------

        global FILENAME
        FILENAME = Path(file_path).stem
        
        # Якщо розмір ок, читаємо файл
        with open(file_path, 'r', encoding='utf8') as f:
            try:
                text = f.read()
                if isShowingTextChangesVar.get():
                    textWidget.delete("0.0", END)
                    textWidget.insert("0.0", text[0:20000])
            except UnicodeDecodeError as e:
                print('Please, check text format in file.')
                textWidget.delete("0.0", END)
                textWidget.insert("0.0", "Error: File encoding is not UTF-8.")

    return openFileWrapped

def handleConfiguration(text, strategy, option, K, WIN, KROK, space, useAbbreviations=True):
    global FILENAME
    original_name = FILENAME
    print(f"PROCESSING {FILENAME}")
    if strategy == GLOBAL:
        if option == SYMBOLS:
            FILENAME = original_name + f'_SC{K}G'
            return mixing_symbols_global(text, K, space)
        elif option == WORDS:
            FILENAME = original_name + f'_SW{K}G'
            return mixing_words_global(text, K)
        elif option == SENTENCES:
            FILENAME = original_name + f'_SS{K}G'
            return mixing_strings_global(text, K, useAbbreviations)
    else: # LOCAL
        if option == SYMBOL_1:
            FILENAME = original_name + f'_SC{K}L1w={WIN}s={KROK}'
            return lok1_mix_symbols_in_words(text, K, WIN, KROK)
        elif option == SYMBOL_2:
            FILENAME = original_name + f'_SC{K}L2w={WIN}s={KROK}'
            return lok2_mix_symbols_within_words(text, K, WIN, KROK)
        elif option == WORD_1:
            FILENAME = original_name + f'_SW{K}L1w={WIN}s={KROK}'
            return lok1_mix_words_in_sentences(text, K, WIN, KROK)
        elif option == WORD_2:
            FILENAME = original_name + f'_SW{K}L2w={WIN}s={KROK}'
            return lok2_mix_words_within_sentences(text, K, WIN, KROK, useAbbreviations)
        elif option == SENTENCE_1:
            FILENAME = original_name + f'_SS{K}L1w={WIN}s={KROK}'
            return lok1_mix_sentences_in_text(text, K, WIN, KROK, useAbbreviations)
        else: # option == SENTENCE_2:
            FILENAME = original_name + f'_SS{K}G'
            return mixing_strings_global(text, K, useAbbreviations)
    return text

def processFile(textWidget, isShowingTextChanges, timeWidget, strategy, option, K, WIN, KROK, space=None, useAbbreviations=True):
    start_time = time.time()

    global text
    if isShowingTextChanges:
        editor_text = textWidget.get("1.0", "end-1c")
        if editor_text.strip() and editor_text.strip() != "[Preview disabled]":
            text = editor_text
    text = handleConfiguration(text, strategy, option, K, WIN, KROK, space, useAbbreviations)

    if isShowingTextChanges:
        textWidget.delete("0.0", END)
        textWidget.insert("0.0", text[0:20000])

    finish_time = time.time()
    timeWidget.configure(text=(f'Time: {(finish_time-start_time):.3f}'))
    print('Work is done.')

def processFolder(textWidget, isShowingTextChanges, timeWidget, strategy, option, K, WIN, KROK, space=None, useAbbreviations=True):
    global file_names_list, input_folder_path, output_folder_path
    if isShowingTextChanges:
        textWidget.delete("0.0", END)
    else:
        textWidget.config(state="normal")
        textWidget.delete("0.0", END)
        textWidget.insert("0.0", "[Preview disabled]")
        textWidget.config(state="disabled")

    if not file_names_list or not input_folder_path or not output_folder_path:
        messagebox.showerror("Input error", "Спочатку натисніть Open Folder і виберіть папку з .txt файлами")
        return

    fileCounter = 0
    save_folder = output_folder_path
    
    global FILENAME
    start_time = time.time()
    preview_lines = []
    
    for input_path in file_names_list:
        randomizedText = ""
        x = os.path.basename(input_path)
        try:
            with open(input_path, 'r', encoding='utf8') as f:
                text = f.read()
            if not text:
                continue

            FILENAME = Path(x).stem
            randomizedText = handleConfiguration(text, strategy, option, K, WIN, KROK, space, useAbbreviations)

            if randomizedText:
                rel_path = os.path.relpath(input_path, input_folder_path)
                rel_dir = os.path.dirname(rel_path)
                target_dir = os.path.join(save_folder, rel_dir)
                os.makedirs(target_dir, exist_ok=True)
                output_path = os.path.join(target_dir, f"{FILENAME}.txt")
                with open(output_path, 'w', encoding='utf8') as f_out:
                    f_out.write(randomizedText)
                if isShowingTextChanges:
                    preview_lines.append(f"{x} done!")
                fileCounter += 1
                print(f"{fileCounter} Finished shuffling for {FILENAME}")
        except Exception:
            if isShowingTextChanges:
                preview_lines.append(f"{x} !!!!!")
            continue

    if isShowingTextChanges and preview_lines:
        textWidget.config(state="normal")
        textWidget.delete("0.0", END)
        textWidget.insert("0.0", "\n".join(preview_lines))

    finish_time = time.time()
    timeWidget.configure(text=(f'Time: {(finish_time - start_time):.3f}'))
    messagebox.showinfo("Done", f"Обробка завершена.\nФайли збережено в:\n{save_folder}")
    print('Work is done.')

def start(textWidget, isShowingTextChangesVar, timeWidget, workModeVar, strategyVar, globalOptionsVar, localOptionsVar, cycleNumberWidget, windowWidget, stepWidget, spaceVar, abbreviationsVar=None):
    def startWrapped():
        try:
            try:
                K = int(cycleNumberWidget.get())
            except Exception:
                messagebox.showerror("Input error", "Invalid Cycle number")
                return

            WIN = 0
            KROK = 0

            workMode = workModeVar.get()
            strategy = strategyVar.get()
            if strategy == GLOBAL:
                option = globalOptionsVar.get()
            else:
                option = localOptionsVar.get()
                try:
                    WIN = int(windowWidget.get())
                except Exception:
                    messagebox.showerror("Input error", "Invalid Window for Local strategy")
                    return

                try:
                    KROK = int(stepWidget.get())
                except Exception as e:
                    messagebox.showerror("Input error", "Invalid Step for Local strategy")
                    return
            
            space = spaceVar.get()
            useAbbreviations = abbreviationsVar.get() if abbreviationsVar else True

            isShowingTextChanges = isShowingTextChangesVar.get() if isShowingTextChangesVar else True

            if workMode == FILE:
                processFile(textWidget, isShowingTextChanges, timeWidget, strategy, option, K, WIN, KROK, space, useAbbreviations)
            else:
                processFolder(textWidget, isShowingTextChanges, timeWidget, strategy, option, K, WIN, KROK, space, useAbbreviations)

        except Exception as e:
            print(e)
    
    def startAsync():
        threading.Thread(target=startWrapped, daemon=True).start()

    return startAsync
