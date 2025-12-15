from django.shortcuts import render
from . models import Notes,Homework,Todo
from .forms import *
from django.contrib import messages
from django.shortcuts import redirect
from django.views import generic
from django.views.generic import DetailView
from youtubesearchpython import VideosSearch
from .forms import dashboard,TodoForm,ConversionForm,ConversionMassForm,ConversionLengthForm
import requests
import wikipedia
from django.contrib.auth.decorators import login_required



# Create your views here.

def home(request):
    return render(request,'home.html')
@login_required
def notes(request):
    if request.method == "POST":
        form=NoteForm(request.POST)
        if form.is_valid():
            notes=Notes(user=request.user,title=request.POST['title'],discription=request.POST['discription'])
            notes.save()
        messages.success(request,f'Your note has been created {request.user.username}succesfully')
    else:
        form=NoteForm()
    notes=Notes.objects.filter(user=request.user)
    context={"notes":notes,"form":form}
    return render(request,'notes.html',context)
@login_required
def delete_notes(request,pk):
    del_note=Notes.objects.get(id=pk)
    del_note.delete()
    return redirect('notes')
@login_required
class NotesDetail(DetailView):
    model=Notes
    template_name='notes_detail.html'

@login_required
def homework(request):
    if request.method=="POST":
        form=HomeworkForm(request.POST)
        if form.is_valid():
            try:
                finished=request.POST['is_finished']
                if finished=="on":
                    finished=True
                else:
                    finished=False
            except:
                finished=False
            homework=Homework(user=request.user,subject=request.POST['subject'],
                              title=request.POST['title'],description=request.POST['description'],
                              due=request.POST['due'],is_finished=finished)
            homework.save()
            messages.success(request,f'Your homework has been created {request.user.username}succesfully')
    else:
        form=HomeworkForm()

    homeworks=Homework.objects.filter(user=request.user)
    homework_done=len(homeworks)==0


    context={"homeworks":homeworks,"homework_done":homework_done,"form":form}
    return render(request,'homework.html',context)
@login_required
def update_homework(request,pk=None):
    homework=Homework.objects.get(id=pk)
    if homework.is_finished == True:
        homework.is_finished=False
    else:
        homework.is_finished=True
    homework.save()
    return redirect('homework')
@login_required
def delete_homework(request,pk=None):
    del_homework=Homework.objects.get(id=pk)
    del_homework.delete()
    return redirect('homework')

def youtube(request):
    if request.method == 'POST':
        form=dashboard(request.POST)
        text=request.POST.get('text','')
        videos=VideosSearch(text,limit=10)
        result_list=[]
        for i in videos.result()['result']:
            result_dict={
                'input':text,
                'title':i['title'],
                'duration':i['duration'],
                'thumbnail':i['thumbnails'][0]['url'],
                'channel':i['channel']['name'],
                'link':i['link'],
                'views':i['viewCount']['short'],
                'published':i['publishedTime']
            }
            desc=''
            if i['descriptionSnippet']:
                for j in i['descriptionSnippet']:
                    desc+=j['text']
            result_dict['description']=desc
            result_list.append(result_dict)
            context={'form':form,'results':result_list}
        return render(request,'youtube.html',context)
    else:
        form=dashboard()

    context={"form":form}
    return render(request,'youtube.html',context)
@login_required
def todo(request):
    if request.method == 'POST':
        form=TodoForm(request.POST)
        if form.is_valid():
            try:
                finished=request.POST['is_finished']
                if finished == 'on':
                    finished=True
                else:
                    finished=False
            except:
                finished=False
            todo=Todo(user=request.user,title=request.POST['title'],is_finished=finished)
            todo.save()
            messages.success(request,f'Your todo has been created {request.user.username}succesfully')
    else:
        form = TodoForm()
    todo=Todo.objects.filter(user=request.user)
    if len(todo)==0:
        todo_done=True
    else:
        todo_done=False
    context={'todo':todo,'form':form,'todo_done':todo_done}
    return render(request,'todo.html',context)
@login_required

def update_todo(request,pk=None):
    todo=Todo.objects.get(id=pk)
    if todo.is_finished==True:
        todo.is_finished=False
    else:
        todo.is_finished=True
    todo.save()
    return redirect('todo')
@login_required
def delete_todo(request,pk=None):
    todo=Todo.objects.get(id=pk)
    todo.delete()
    return redirect('todo')
def books(request):
    if request.method=="POST":
        form=dashboard(request.POST)
        text=request.POST.get('text','')
        url="https://www.googleapis.com/books/v1/volumes?q="+text
        r=requests.get(url)
        answer=r.json()
        result_list=[]
        if 'items' in answer:
            for item in answer['items'][:10]:
                volume_info = item.get('volumeInfo', {})
                image_links = volume_info.get('imageLinks', {})

                result_dict = {
                    'title': volume_info.get('title', ''),
                    'subtitle': volume_info.get('subtitle', ''),
                    'description': volume_info.get('description', ''),
                    'count': volume_info.get('pageCount', ''),
                    'categories': volume_info.get('categories', []),
                    'rating': volume_info.get('averageRating', ''),
                    'thumbnail': image_links.get('thumbnail', ''),
                    'preview': volume_info.get('previewLink', ''),
                }
                result_list.append(result_dict)

        context = {'form': form, 'results': result_list}
        return render(request, 'books.html', context)
    else:
        form=dashboard()
    context={'form':form}
    return render(request,'books.html',context)

def dictionary(request):
    if request.method== "POST":
        form = dashboard(request.POST)
        text=request.POST.get('text','')
        url="https://api.dictionaryapi.dev/api/v2/entries/en/{word}"+text
        r=requests.get(url)
        answer=r.json()
        try:
            phonetics=answer[0]['phonetics'][0]['text']
            audio=answer[0]['phonetics'][0]['audio']
            definition=answer[0]['meanings'][0]['definitions'][0]['definition']
            example=answer[0]['meanings'][0]['definitions'][0]['example']
            synonyms=answer[0]['meanings'][0]['definitions'][0]['synonyms']
            context={'form':form,'input':text,'phonetics':phonetics,'audio':audio,'definition':definition,'example':example,'synonyms':synonyms}
        except:
            context={
                'form':form,
                'input':''

            }
        return render(request,'dictionary.html',context)
    else:
        form = dashboard()
        context={'form':form}
    return render(request,'dictionary.html',context)
def wiki(request):
    if request.method == "POST":
        text=request.POST.get('text','').strip()
        if not text:
            return render(request,'wiki.html',{
                'error': 'please enter a search term'
            })
        try:
            search = wikipedia.page(text)
            return render(request,'wiki.html',{
                'title':search.title,
                'link': search.url,
                'details': search.summary

            })
        except wikipedia.DisambiguationError as e:
            return render (request,'wiki.html',{
                'error':'No wikipedia page found.'
            })
    return render(request,'wiki.html')

def conversion(request):
    if request.method == "POST":
        form=ConversionForm(request.POST)
        if request.POST['measurement'] == 'length':
            measurment_form = ConversionLengthForm
            context = {'form': form,
                       'm_form': measurment_form,
                       'input':True
                       }
            if 'input' in request.POST:
                first = request.POST['measure1']
                second = request.POST['measure2']
                input = request.POST['input']
                answer = ''
                if input and int(input) >= 0:
                    if first == 'yard' and second == 'foot':
                        answer = f'{input} yard = {int(input) * 3} foot'
                    if first == 'foot' and second == 'yard':
                        answer = f'{input} foot = {int(input) / 3} yard'

                context = {'form': form,
                           'm_form': measurment_form,
                           'input': True,
                           'answer': answer
                           }
        if request.POST['measurement'] == 'mass':
            measurment_form = ConversionMassForm
            context = {'form': form,
                       'm_form': measurment_form,
                       'input': True
                       }
            if 'input' in request.POST:
                first = request.POST['measure1']
                second = request.POST['measure2']
                input = request.POST['input']
                answer = ''
                if input and int(input) >= 0:
                    if first == 'pound' and second == 'kilogram':
                        answer = f'{input} pound = {int(input) * 0.453592} kilogram'
                    if first == 'kilogram' and second == 'pound':
                        answer = f'{input} kilogram = {int(input) * 2.20462} pound'

                context = {'form': form,
                           'm_form': measurment_form,
                           'input': True,
                           'answer': answer}
    else:
        form = ConversionForm()
        context = {'form': form,
                    'input': False}


    return render(request,'conversion.html',context)
def registration(request):
    if request.method == 'POST':
        form=UserRegistrationform(request.POST)
        if form.is_valid():
            form.save()
            username=form.cleaned_data.get('username')
            messages.success(request,f'Account created for {username}!')
            return redirect('login')
    else:
        form = UserRegistrationform()
    context={
        'form':form
    }
    return render(request,'registration.html',context)
@login_required
def profile(request):
    homeworks = Homework.objects.filter(is_finished=False, user=request.user)
    todos = Todo.objects.filter(is_finished=False, user=request.user)
    if len(homeworks) == 0:
        homework_done = True
    else:
        homework_done = False
    if len(todos) == 0:
        todo_done = True
    else:
        todo_done = False
    context = {
        'homeworks': homeworks,
        'homework_done': homework_done,
        'todos': todos,
        'todo_done': todo_done
    }
    return render(request,'profile.html',context)