import urllib.request, urllib.error
import requests
import mojimoji

from django.http      import HttpRequest
from django.contrib   import messages
from django.views     import generic
from .models          import m01_books, m02_searchindex
from .forms           import SearchForm


class IndexView(generic.ListView):
    model         = m01_books
    template_name = "result.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        search_word = ''
        default_data = {
            'search_word': search_word
            }
        search_form            = SearchForm(initial=default_data)
        context['search_form'] = search_form
        
        return context
    
    def get_queryset(self):
        books = m01_books.objects.order_by('-m01_year')[:10]
        
        cf = CommonFunctions()
        
        for book in books:
            #タイトル整形
            if(book.m01_245a > ' '):
                book.m01_245a = cf.TrimTitle(book.m01_245a)
            
            #著者名整形
            if(book.m01_700a > ' '):
                book.m01_700a = cf.TrimAuthor(book.m01_700a)
        
        return books


class SearchView(generic.ListView):
    model         = m02_searchindex
    template_name = "result.html"
    
    paginate_by = 10
    
    def post(self, request, *args, **kwargs):
        form_value = [
            self.request.POST.get('search_word', None       ),
            self.request.POST.get('sort_order',  'year_desc'), #ソートの初期値
        ]
        request.session['form_value'] = form_value
        
        self.request.GET = self.request.GET.copy()
        self.request.GET.clear
        
        return self.get(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        search_word  = ''
        sort_order   = ''
        
        default_data = {
            'search_word': search_word,
            }
        
        search_form            = SearchForm(initial=default_data)
        context['search_form'] = search_form
        context['order_form']  = True
        context['sort_order']  = self.request.session['form_value'][1]
        
        return context
    
    def get_queryset(self):
        
        search_word = mojimoji.han_to_zen(self.request.session['form_value'][0])
        
        if 'order' in self.request.GET:
            self.request.session['form_value'][1] = self.request.GET['order']
        
        if   self.request.session['form_value'][1] == 'price_desc':
            sort_order2 = '-m02_price'
            sort_order1 = '-m01_price'
        elif self.request.session['form_value'][1] == 'price_asc':
            sort_order2 = 'm02_price'
            sort_order1 = 'm01_price'
        elif self.request.session['form_value'][1] == 'year_desc':
            sort_order2 = '-m02_year'
            sort_order1 = '-m01_year'
        elif self.request.session['form_value'][1] == 'year_asc':
            sort_order2 = 'm02_year'
            sort_order1 = 'm01_year'
        else:
            sort_order2 = '-m02_year'
            sort_order1 = '-m01_year'
        
        results = m02_searchindex.objects.values_list('m02_code').filter(m02_word__icontains=search_word).order_by(sort_order2)[:100]
        books   = m01_books.objects.filter(m01_code__in=results).order_by(sort_order1)
        
        cf = CommonFunctions()
        
        for book in books:
            #タイトル整形
            if(book.m01_245a > ' '):
                book.m01_245a = cf.TrimTitle(book.m01_245a)
            
            #著者名整形
            if(book.m01_700a > ' '):
                    book.m01_700a = cf.TrimAuthor(book.m01_700a)
        
        return books


class BookDetailView(generic.DetailView):
    model         = m01_books
    template_name = "detail.html"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        search_word = ''
        default_data = {
            'search_word': search_word
            }
        search_form            = SearchForm(initial=default_data)
        context['search_form'] = search_form
        
        # pk    = self.kwargs.get("pk")
        # books = m01_books.objects.filter(m01_code=pk).values()
        # pk    = self.kwargs.get("pk")
        # books = m01_books.objects.filter(m01_code=pk)
        books = context.get('object')
        
        print(books.m01_code)
        
        cf = CommonFunctions()
        
        #タイタイトル整形
        if(books.m01_245a > ' '):
            books.m01_245a = cf.TrimTitle(books.m01_245a)
        
        #著者名整形
        if(books.m01_700a > ' '):
                books.m01_700a = cf.TrimAuthor(books.m01_700a)
        
        #画像チェック
        # if(books.m01_isbn10 > ' '):
        #     books.m01_sisbn10 = cf.ChkImage(books.m01_isbn10)
        # else:
        #     books.m01_sisbn10 = "/static/assets/now-printing.gif"
        
        context['books'] = books
        
        return context


class CommonFunctions():
    def TrimTitle(self, title):
        title = title.replace(' : ', '　')
        title = mojimoji.zen_to_han(title, kana=False)
        return title

    def TrimAuthor(self, author):
        author = mojimoji.zen_to_han(author, kana=False)
        author = author.replace('，', ''  )
        author = author.replace('__', '，')
        return author
    
    def ChkImage(self, isbn):
        uri = f'https://images-na.ssl-images-amazon.com/images/P/{isbn}.09.LZZZZZZZ'
        
        try:
            f = urllib.request.urlopen(uri)
            f.close()
            res = requests.get(uri)
            if(int(res.headers['Content-Length']) < 100):
                uri = "/static/assets/now-printing.gif"
            
            return uri
        except:
            uri = "/static/assets/now-printing.gif"
            return uri
    
    def CnvZen2Han(self, val):
        val = mojimoji.zen_to_han(val, kana=False)
        return val
    
    def CnvHan2Zan(self, val):
        val = mojimoji.han_to_zen(val, digit=False)
        return val


