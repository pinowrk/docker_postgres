from django  import forms
#from .models import m01_books, m02_searchindex

class SearchForm(forms.Form):
    search_word = forms.CharField(
        initial  = '',
        label    = '検索ワード',
        required = False
    )
