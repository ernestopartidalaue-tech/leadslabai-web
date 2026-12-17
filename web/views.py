from django.conf import settings as cfg
from django.http import Http404,HttpResponse
from django.shortcuts import render,redirect,get_object_or_404
from django.db.models import Q
from django.core.cache import cache
from django import forms
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from PIL import Image,ImageOps
import json
from .models import Lead,Case,Insight,EditorialPhoto
from .content import ES,EN

class Contact(forms.ModelForm):
    class Meta:
        model=Lead
        exclude=['handled']
    consent=forms.BooleanField()

def paths(lang):
    return ['/'+lang+'/'+(p[0]+'/' if p[0] else '') for p in (EN if lang=='en' else ES)]

def robots(request):
    return HttpResponse('User-agent: *\n'+('Disallow: /admin/\nSitemap: '+cfg.ORIGIN+'/sitemap.xml' if cfg.PUBLIC else 'Disallow: /'),content_type='text/plain')

def sitemap(request):
    urls=[f'<url><loc>{cfg.ORIGIN}{u}</loc></url>' for lang in ('en','es-mx') for u in paths(lang)]
    for model in [Case,Insight]:
        urls.extend(f'<url><loc>{cfg.ORIGIN}{o.get_absolute_url()}</loc><lastmod>{o.updated.date()}</lastmod></url>' for o in model.visible())
    return HttpResponse('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(urls)+'</urlset>',content_type='application/xml')

def photo(request,kind,pk):
    if kind=='editorial':item=get_object_or_404(EditorialPhoto,pk=pk,authorized=True)
    elif kind not in ['case','insight']:raise Http404
    else:item=get_object_or_404((Case if kind=='case' else Insight).visible(),pk=pk)
    if not item.image:raise Http404
    with Image.open(item.image) as im:
        im.thumbnail((1600,1200))
        res=HttpResponse(content_type='image/webp')
        ImageOps.exif_transpose(im).convert('RGB').save(res,'WEBP',quality=86)
        return res

@require_http_methods(['GET','POST'])
def page(request,lang,section='',slug=None):
    if lang not in ['es-mx','en']:raise Http404
    en=lang=='en'
    pages=EN if en else ES
    other='es-mx' if en else 'en'
    urls=paths(lang)
    try:i=[p[0] for p in pages].index(section)
    except ValueError:raise Http404
    _,name,title,summary,example,decision=pages[i]
    alt=paths(other)[i]
    nav=[(urls[j],pages[j][1]) for j in (1,2,4,3,5,6,7,8)]
    choices=['Learn with us','Transform my business','Test an agent'] if en else ['Aprender con IA','Transformar mi empresa','Probar un agente']
    routes=list(zip(urls[1:4],choices,[a[1] for a in pages[1:4]]))
    obj=None
    items=[]
    featured=Case.visible().filter(language=lang,featured=True)[:2] if not i else []
    q=request.GET.get('q','')[:100]
    tag=request.GET.get('tag','')[:100]
    service=request.GET.get('service','')[:100]
    tags=services=[]
    image=''
    origin=cfg.ORIGIN
    canonical=cfg.ORIGIN+request.path
    visual=EditorialPhoto.objects.filter(page=i,authorized=True).first() if not slug else None
    if visual:image=cfg.ORIGIN+f'/photo/editorial/{visual.pk}/'
    schema={'@context':'https://schema.org','@type':'WebSite' if i==0 else 'WebPage','name':title,'url':canonical,'publisher':{'@type':'Organization','name':'LeadsLab AI','url':cfg.ORIGIN}}
    if i in (6,7):
        model=Case if i==6 else Insight
        items=model.visible().filter(language=lang)
        field='sector' if i==6 else 'category'
        tags=items.order_by(field).values_list(field,flat=True).distinct()
        if i==6:services=items.order_by('service').values_list('service',flat=True).distinct()
        if slug:
            obj=get_object_or_404(items,slug=slug)
            translation=model.visible().filter(Q(pk=obj.translation_id)|Q(translation=obj),language=other).first()
            alt=translation.get_absolute_url() if translation else ''
            title,summary=obj.title,obj.summary
            items=items.exclude(pk=obj.pk).filter(**{field:getattr(obj,field)})[:3]
            schema.update(name=title,headline=title,datePublished=obj.published.isoformat(),dateModified=obj.updated.isoformat())
            if i==7:schema.update({'@type':'Article','author':{'@type':'Person','name':obj.author,'description':obj.bio}})
            if obj.image:
                image=cfg.ORIGIN+f'/photo/{model.__name__.lower()}/{obj.pk}/'
                schema['image']=image
        else:
            if q:items=items.filter(Q(title__icontains=q)|Q(body__icontains=q)|Q(summary__icontains=q))
            if tag:items=items.filter(**{field:tag})
            if service and i==6:items=items.filter(service=service)
    elif slug:raise Http404
    form=None
    if request.method=='POST' and i!=9:return HttpResponse(status=405)
    if i==9:
        form=Contact(request.POST if request.method=='POST' else None,initial={'topic':request.GET.get('topic','business')})
        if en:
            form.fields['name'].label='Name'
            form.fields['message'].label='Message'
        else:
            form.fields['topic'].label='Interés'
            form.fields['message'].label='Mensaje'
        form.fields['consent'].label='I agree to the use of my data to answer my inquiry.' if en else 'Acepto el uso de mis datos para responder a mi consulta.'
        if request.method=='POST' and form.is_valid():
            key='contact:'+request.META.get('REMOTE_ADDR','')
            cache.add(key,0,600)
            if cache.incr(key)>5:return HttpResponse(status=429)
            form.save()
            messages.success(request,'Request received.' if en else 'Recibimos tu consulta.')
            return redirect(urls[9])
    next_url={1:urls[9]+'?topic=academy',2:urls[11],3:urls[9]+'?topic=lab',4:urls[11],5:urls[1],6:urls[2],7:urls[5],8:urls[9],10:urls[9],11:urls[9]+'?topic=pilot'}.get(i)
    next_text=('Explore EstrategAI' if en else 'Conocer EstrategAI') if i in (2,4) else (('Explore Academy' if en else 'Explorar Academy') if i==5 else ('Business' if en else 'Empresas') if i==6 else ('Method' if en else 'Método') if i==7 else ('Contact us' if en else 'Hablemos'))
    data=json.dumps(schema).replace('<','\\u003c')
    noindex=not cfg.PUBLIC or bool(request.GET)
    wa=cfg.WHATSAPP if cfg.WHATSAPP.isdigit() else ''
    return render(request,'site.html',locals())
