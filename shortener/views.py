from django.shortcuts import render, redirect, get_object_or_404
from .forms import URLForm
from .utils import generate_short_code, generate_qr_code
from .models import ShortenedURL

def url_home(request):

    if request.method == 'POST':
        form = URLForm(request.POST)
        if form.is_valid():
            original_url = form.cleaned_data['original_url']
            custom_code = form.cleaned_data.get('custom_code', '').strip()

            # check if the url already exist
            existing_url = ShortenedURL.objects.filter(original_url=original_url).first()
            
            if existing_url and not custom_code:
                short_code = existing_url.short_code
                short_url = request.build_absolute_uri(f'/{short_code}/')

                if existing_url.qr_code_base64:
                    qr_code = existing_url.qr_code_base64
                else:
                    qr_code = generate_qr_code(short_url)
                    existing_url.qr_code_base64 = qr_code
                    existing_url.save()
            else:

                if custom_code:
                    short_code = custom_code
                else:
                    short_code = generate_short_code()

                short_url  = request.build_absolute_uri(f'/{short_code}/')
                qr_code = generate_qr_code(short_url)

                shortened = ShortenedURL.objects.create(
                    original_url=original_url,
                    short_code=short_code,
                    qr_code_base64 = qr_code,
                )

            request.session['short_url'] = short_url
            request.session['qr_code'] = qr_code

            return redirect('shortener:url_home')

        else:
            context = {
                'form': form,
                'short_url': None,
                'qr_code': None,
            }
            return render(request, 'shortener/url_home.html', context)

    else:
        form = URLForm()

        short_url = request.session.pop('short_url', None)
        qr_code   = request.session.pop('qr_code', None)

        recent_link = ShortenedURL.objects.first()

        context = {
            'form': form,
            'short_url': short_url,
            'qr_code': qr_code,
            'recent_link': recent_link,
        }

    return render(request, 'shortener/url_home.html', context)


def redirect_to_original(request, short_code):
    url_obj = get_object_or_404(ShortenedURL, short_code=short_code)
    return redirect(url_obj.original_url)
