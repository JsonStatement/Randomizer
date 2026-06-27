from tkinter import *
from tkinter.ttk import Checkbutton
from tkinter import scrolledtext
import logicNLP
import time
import os
from tkinter import * 
from tkinter import ttk

from tkinter.filedialog import asksaveasfile, askopenfile, askdirectory, askopenfilename



window = Tk()
# window.state("zoomed")
window.title("NLP")
window.geometry("1350x760")
window.minsize(1350, 760)

tab_control = ttk.Notebook(window)


tab1 = ttk.Frame(tab_control)
tab2 = ttk.Frame(tab_control)

tab_control.add(tab1, text='file')  
tab_control.add(tab2, text='folder')


def open_file():
	global text
	files = [('All Files', '*.*'), 
         ('Python Files', '*.py'),
         ('Text Document', '*.txt')]
	file = askopenfilename(filetypes=files, defaultextension=files)
	print(file)
	with open(file, 'r', encoding='utf8') as f:
		text = f.read()
		f.close()
	txt.insert("0.0", text[0:20000])
	

def save_file():
	files = [('All Files', '*.*'),
             ('Python Files', '*.py'),
             ('Text Document', '*.txt')]

	file = asksaveasfile(filetypes=files, defaultextension = files )
	file = open(file.name, 'w', encoding='utf8')
	file.write(tt)
	file.close()

def preproc():
	files_ = [('All Files', '*.*'), 
         ('Python Files', '*.py'),
         ('Text Document', '*.txt')]
	file = askopenfile(mode='r', filetypes=files_, defaultextension=files_)
	text = file.read()

	text = text.translate ({ord(c): " " for c in "--@#$%^&*()[]»{};:,/<>\|`~-=_+"}).replace('"',' ')
	text = text.replace("!"," ").replace("'","").replace("?"," ").lower()
	text = ' '.join(text.split())[3:]
	txt.insert("0.0", text[0:20000])
	file.close()

	file = asksaveasfile(filetypes=files_, defaultextension = files_)
	file = open(file.name, 'w')
	file.write(tt)
	file.close()


#TODO: .

def clicked(text,name,space=None):

	global tt
	try:
		K = int(entry_txt1.get())
	except:
		pass
	try:
		WIN = int(entry_txt2.get())
		KROK = int(entry_txt3.get())
	except:
		pass

	print("foo called: ",name)
	start_time = time.time()
	while True:
		if name == 'mixing_symbols_global':
			txt.delete("0.0",END)
			tt = logicNLP.mixing_symbols_global(text, K, space)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'mixing_words_global':
			txt.delete("0.0",END)
			tt = logicNLP.mixing_words_global(text, K)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'mixing_strings_global':
			txt.delete("0.0",END)
			tt = logicNLP.mixing_strings_global(text, K)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'lok2_mix_symbols_within_words':
			txt.delete("0.0",END)
			tt = logicNLP.lok2_mix_symbols_within_words(text, K, WIN, KROK)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'lok2_mix_words_within_sentences':
			txt.delete("0.0",END)
			tt = logicNLP.lok2_mix_words_within_sentences(text, K, WIN, KROK)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'lok1_mix_symbols_in_words':
			txt.delete("0.0",END)
			tt = logicNLP.lok1_mix_symbols_in_words(text, K, WIN, KROK)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'lok1_mix_words_in_sentences':
			txt.delete("0.0",END)
			tt = logicNLP.lok1_mix_words_in_sentences(text, K, WIN, KROK)
			txt.insert("0.0", tt[0:20000])
			break
		elif name == 'lok1_mix_sentences_in_text':
			txt.delete("0.0",END)
			tt = logicNLP.lok1_mix_sentences_in_text(text, K, WIN, KROK)
			txt.insert("0.0", tt[0:20000])
			break
	finish_time = time.time()
	time_shower.configure(text=(f'Time: {(finish_time-start_time):.3f}'))


chk_state = BooleanVar()
chk_state.set(False)
chk = Checkbutton(text="Враховувати пробіли", var=chk_state)


txt = scrolledtext.ScrolledText(width=80,height=40)

time_shower = Label(text="time :)")


btn1 = Button(tab1, text="Глобальне перемішування символів", command=lambda: clicked(text, name='mixing_symbols_global', space=chk_state.get()))
btn2 = Button(tab1, text="Глобальне перемішування слів", command=lambda: clicked(text, name='mixing_words_global'))
btn3 = Button(tab1, text="Глобальне перемішування речень", command=lambda: clicked(text, name='mixing_strings_global'))

btn4 = Button(tab1, text="Локально 2 символи", command=lambda: clicked(text, name='lok2_mix_symbols_within_words'))
btn5 = Button(tab1, text="Локально 2 слова", command=lambda: clicked(text, name='lok2_mix_words_within_sentences'))
btn6 = Button(tab1, text="Локально 2 речення", command=lambda: clicked(text, name='mixing_strings_global'))

btn7 = Button(tab1, text="Локально 1 символи", command=lambda: clicked(text, name='lok1_mix_symbols_in_words'))
btn8 = Button(tab1, text="Локально 1 слова", command=lambda: clicked(text, name='lok1_mix_words_in_sentences'))
btn9 = Button(tab1, text="Локально 1 речення", command=lambda: clicked(text, name='lok1_mix_sentences_in_text'))

btn_del = Button(tab1, text="delete", command=lambda: txt.delete("0.0", END))
btn_open = Button(tab1, text='open file', command=open_file)
btn_save = Button(tab1, text='save as', command=save_file)

btn_preproc = Button(tab1, text="preproc", command=preproc)

lbl1 = Label(text="Кількість перемішувань")
lbl2 = Label(text="Вікно")
lbl3 = Label(text="Крок")

entry_txt1 = Entry(width=10)
entry_txt2 = Entry(width=10)
entry_txt3 = Entry(width=10)


lbl1.place(x=800, y=230)
lbl2.place(x=960, y=230)
lbl3.place(x=1060, y=230)

entry_txt1.place(x=840,y=250)
entry_txt2.place(x=947,y=250)
entry_txt3.place(x=1045,y=250)

btn1.place(x=700,y=40)
btn2.place(x=700,y=80)
btn3.place(x=700,y=120)
btn4.place(x=930,y=40)
btn5.place(x=930,y=80)
btn6.place(x=930,y=120)
btn7.place(x=1080,y=40)
btn8.place(x=1080,y=80)
btn9.place(x=1080,y=120)

btn_del.place(x=700,y=610)

btn_open.place(x=700,y=300)

btn_save.place(x=700,y=330)

btn_preproc.place(x=1200,y=510)

chk.place(x=700, y=35)

time_shower.place(x=960, y=180)

txt.place(x=25,y=25)


#TODO: 
### folder mode

def clicked2(file_names_dict,name,space=None):
	txt.delete("0.0",END)
	gg = 0
	directory_for_save = askdirectory()
	for root,_,_ in os.walk(directory_for_save):
		save_folder = root
		break
	
	global tt
	try:
		K = int(entry_txt1.get())
	except:
		pass
	try:
		WIN = int(entry_txt2.get())
		KROK = int(entry_txt3.get())
	except:
		pass

	print("foo called: ",name)

	for i,j in file_names_dict.items():
		for x in j:
			with open(f"{i}/{x}") as f:
				text = f.read()
				f.close()
	
				start_time = time.time()
				while True:
					if name == 'mixing_symbols_global':
						tt = logicNLP.mixing_symbols_global(text, K, space)

						break
					elif name == 'mixing_words_global':
						tt = logicNLP.mixing_words_global(text, K)

						break
					elif name == 'mixing_strings_global':
						tt = logicNLP.mixing_strings_global(text, K)

						break
					elif name == 'lok2_mix_symbols_within_words':
						tt = logicNLP.lok2_mix_symbols_within_words(text, K, WIN, KROK)

						break
					elif name == 'lok2_mix_words_within_sentences':
						tt = logicNLP.lok2_mix_words_within_sentences(text, K, WIN, KROK)

						break
					elif name == 'lok1_mix_symbols_in_words':
						tt = logicNLP.lok1_mix_symbols_in_words(text, K, WIN, KROK)

						break
					elif name == 'lok1_mix_words_in_sentences':
						tt = logicNLP.lok1_mix_words_in_sentences(text, K, WIN, KROK)

						break
					elif name == 'lok1_mix_sentences_in_text':

						tt = logicNLP.lok1_mix_sentences_in_text(text, K, WIN, KROK)

						break
				txt.insert(str(float(gg)), f'{x} done!\n' )
				print(gg)
				gg +=1
				finish_time = time.time()
				time_shower.configure(text=(f'Time: {(finish_time-start_time):.3f}'))

			with open(f'{save_folder}/{x[0:-4]}_randomized.txt','w') as f:
				
				#for_save = open(f'{x}+shaffled.txt','w')

				f.write(tt)

# file = asksaveasfile(filetypes=files, defaultextension = files )
# file = open(file.name, 'w')
# file.write(tt)
# file.close()


def open_folder():

	global file_names_dict

	directory = askdirectory()

	file_names_dict = {}

	for root, dirs, file in os.walk(directory):
		if root in file_names_dict:
			file_names_dict[root].append(file)
		else:	
			file_names_dict[root] = file


btn11 = Button(tab2, text="Глобальне перемішування символів", command=lambda: clicked2(file_names_dict, name='mixing_symbols_global', space=chk_state.get()))
btn22 = Button(tab2, text="Глобальне перемішування слів", command=lambda: clicked2(file_names_dict, name='mixing_words_global'))
btn33 = Button(tab2, text="Глобальне перемішування речень", command=lambda: clicked2(file_names_dict, name='mixing_strings_global'))

btn44 = Button(tab2, text="Локально 2 символи", command=lambda: clicked2(file_names_dict, name='lok2_mix_symbols_within_words'))
btn55 = Button(tab2, text="Локально 2 слова", command=lambda: clicked2(file_names_dict, name='lok2_mix_words_within_sentences'))
btn66 = Button(tab2, text="Локально 2 речення", command=lambda: clicked2(file_names_dict, name='mixing_strings_global'))

btn77 = Button(tab2, text="Локально 1 символи", command=lambda: clicked2(file_names_dict, name='lok1_mix_symbols_in_words'))
btn88 = Button(tab2, text="Локально 1 слова", command=lambda: clicked2(file_names_dict, name='lok1_mix_words_in_sentences'))
btn99 = Button(tab2, text="Локально 1 речення", command=lambda: clicked2(file_names_dict, name='lok1_mix_sentences_in_text'))

btn11.place(x=700,y=40)
btn22.place(x=700,y=80)
btn33.place(x=700,y=120)
btn44.place(x=930,y=40)
btn55.place(x=930,y=80)
btn66.place(x=930,y=120)
btn77.place(x=1080,y=40)
btn88.place(x=1080,y=80)
btn99.place(x=1080,y=120)


btn_open_folder = Button(tab2, text='open folder', command=open_folder)

btn_open_folder.place(x=700, y=300)


tab_control.pack(expand=1, fill='both')

window.mainloop()
