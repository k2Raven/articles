import json
from http import HTTPStatus
from urllib.parse import urlencode

from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Q
from django.http import JsonResponse, HttpResponse, HttpResponseNotAllowed
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from webapp.forms import ArticleForm, SimpleSearchForm
from webapp.models import Article


class IndexView(ListView):
    template_name = 'article/index.html'
    context_object_name = 'articles'
    model = Article
    ordering = ['-created_at']
    paginate_by = 3
    paginate_orphans = 3

    def get_search_form(self):
        return SimpleSearchForm(self.request.GET)

    def get_search_value(self):
        if self.form.is_valid():
            return self.form.cleaned_data['search']
        return None

    def get(self, request, *args, **kwargs):
        self.form = self.get_search_form()
        self.search_value = self.get_search_value()
        return super().get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['form'] = self.form
        if self.search_value:
            context['query'] = urlencode({'search': self.search_value})
            context['search'] = self.search_value
        return context

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.search_value:
            query = (Q(title__icontains=self.search_value) |
                     Q(content__icontains=self.search_value) |
                     Q(author__icontains=self.search_value))
            queryset = queryset.filter(query)
        return queryset

class ArticleView(DetailView):
    template_name = 'article/view.html'
    model = Article

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comments.order_by('-created_at')
        return context


class ArticleCreateView(LoginRequiredMixin, CreateView):
    template_name = 'article/create.html'
    model = Article
    form_class = ArticleForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:article_view', kwargs={'pk': self.object.pk})


class ArticleUpdateView(PermissionRequiredMixin, UpdateView):
    template_name = 'article/update.html'
    model = Article
    form_class = ArticleForm
    permission_required = 'webapp.change_article'

    def has_permission(self):
        return super().has_permission() or self.get_object().author == self.request.user

    def get_success_url(self):
        return reverse('webapp:article_view', kwargs={'pk': self.object.pk})


class ArticleDeleteView(PermissionRequiredMixin, DeleteView):
    template_name = 'article/delete.html'
    model = Article
    success_url = reverse_lazy('webapp:article_list')
    permission_required = 'webapp.delete_article'


class TestView(View):
    def get(self, request, *args, **kwargs):
        answer = {'test': 123, 'qwe': 'Text'}

        print(args)
        print(kwargs)
        print(self.request.user)
        if self.request.body:
            print(self.request.body)
            answer['body'] = json.loads(self.request.body)
        return JsonResponse(answer)

    def post(self, request, *args, **kwargs):
        answer = {'test': 123, 'qwe': 'Text'}

        print(args)
        print(kwargs)
        print(self.request.user)
        if self.request.body:
            print(self.request.body)
            answer['body'] = json.loads(self.request.body)
        return JsonResponse(answer)


@ensure_csrf_cookie
def get_token_view(request, *args, **kwargs):
    if request.method == 'GET':
        return HttpResponse()
    return HttpResponseNotAllowed('Only GET request are allowed')


class ArticleApiView(View):
    def get(self, request, *args, **kwargs):
        fields = ('id', 'title', 'content', 'author', 'status', 'created_at', 'updated_at')
        articles = Article.objects.values(*fields)
        return JsonResponse(list(articles), safe=False)

    def post(self, request, *args, **kwargs):
        if request.body:
            data = json.loads(request.body)
            article = Article.objects.create(**data)
            data['id'] = article.id
            return JsonResponse(data, status=HTTPStatus.CREATED)
        else:
            return JsonResponse({'error': 'No data provided'}, status=HTTPStatus.BAD_REQUEST)
