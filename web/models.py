from django.db import models as m
from django.core.exceptions import ValidationError
from django.utils.timezone import now


class Entry(m.Model):
    language=m.CharField(max_length=5,choices=[('es-mx','Español'),('en','English')])
    title=m.CharField('Título',max_length=150)
    slug=m.SlugField(max_length=100)
    translation=m.OneToOneField('self',blank=True,null=True,on_delete=m.SET_NULL,related_name='original')
    summary=m.TextField('Respuesta breve / extracto',max_length=400)
    body=m.TextField('Contenido')
    seo_title=m.CharField(max_length=90,blank=True)
    description=m.CharField('Meta descripción',max_length=180,blank=True)
    image=m.ImageField('Fotografía',upload_to='photos/',blank=True)
    alt=m.CharField(max_length=200,blank=True)
    rights=m.TextField('Derechos de imagen (privado)',blank=True)
    status=m.CharField(max_length=12,choices=[('draft','Borrador'),('review','En revisión'),('live','Publicado')],default='draft')
    published=m.DateTimeField('Fecha de publicación',default=now)
    updated=m.DateTimeField(auto_now=True)
    class Meta:
        abstract=True
        unique_together=('language','slug')
    def __str__(self): return self.title
    def clean(self):
        if self.image and (not self.alt.strip() or not self.rights.strip() or self.image.size>8000000):
            raise ValidationError('La foto requiere alt, derechos y máximo 8 MB.')
        if self.translation_id and (self.translation.language==self.language or self.translation.translation_id or hasattr(self,'original')):
            raise ValidationError('Enlaza una sola vez desde la traducción al original de otro idioma.')
        if self.status=='live' and not type(self).objects.filter(pk=self.pk,status__in=['review','live']).exists():
            raise ValidationError('Guarda en revisión antes de publicar.')
    def get_absolute_url(self):
        section='insights' if isinstance(self,Insight) else ('experience' if self.language=='en' else 'experiencia')
        return f'/{self.language}/{section}/{self.slug}/'
    @classmethod
    def visible(cls):
        return cls.objects.filter(status='live',published__lte=now()).order_by('-published')

class Insight(Entry):
    category=m.CharField('Categoría',max_length=90)
    author=m.CharField('Autor',max_length=100)
    bio=m.TextField('Biografía')
    sources=m.TextField('Referencias')

class Case(Entry):
    company=m.CharField('Empresa',max_length=120)
    sector=m.CharField(max_length=100)
    line=m.CharField('Línea responsable',max_length=100)
    service=m.CharField('Servicio',max_length=120)
    scope=m.TextField('Alcance y contexto')
    method=m.TextField('Método y solución')
    stage=m.CharField('Estado del proyecto',max_length=120)
    results=m.TextField('Resultados medidos con periodo, base y fuente',blank=True)
    learning=m.TextField('Aprendizaje')
    testimony=m.TextField('Testimonio autorizado',blank=True)
    evidence=m.TextField('Evidencia privada',blank=True)
    authorized=m.BooleanField('Autorización documentada',default=False)
    featured=m.BooleanField('Destacar en inicio',default=False)
    class Meta(Entry.Meta):
        verbose_name='Experiencia'
    def clean(self):
        super().clean()
        if self.status=='live' and not (self.authorized and self.evidence.strip()):
            raise ValidationError('Faltan autorización y evidencia.')
    @classmethod
    def visible(cls):
        return super().visible().filter(authorized=True).exclude(evidence='')

class Lead(m.Model):
    name=m.CharField('Nombre',max_length=100)
    email=m.EmailField()
    topic=m.CharField(max_length=50,choices=[('academy','Academy'),('business','Empresas / Business'),('lab','AI Lab'),('pilot','Piloto / Pilot')])
    message=m.TextField(max_length=2000)
    consent=m.BooleanField()
    created=m.DateTimeField(auto_now_add=True)
    handled=m.BooleanField('Atendido',default=False)
    def __str__(self):return self.name

class EditorialPhoto(m.Model):
    page=m.PositiveSmallIntegerField(unique=True,choices=list(enumerate(['Inicio','Academy','Empresas','AI Lab','Soluciones','Método','Experiencia','Insights','Nosotros','Contacto','Privacidad','EstrategAI'])))
    image=m.ImageField(upload_to='editorial/')
    rights=m.TextField('Autorización y crédito')
    alt_es=m.CharField(max_length=200)
    alt_en=m.CharField(max_length=200)
    authorized=m.BooleanField('Aprobada para web',default=False)
    class Meta:
        verbose_name='Fotografía editorial'
    def __str__(self):return self.get_page_display()
