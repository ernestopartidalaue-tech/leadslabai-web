from django.test import TestCase,Client
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Case,Insight,Lead
from .views import paths
import json,re,xml.etree.ElementTree as ET

class Site(TestCase):
    def test_pages(self):
        for lang in ('es-mx','en'):
            for path in paths(lang):
                r=self.client.get(path)
                self.assertEqual(r.status_code,200)
                html=r.content.decode()
                self.assertEqual(html.count('<h1>'),1)
                json.loads(re.search('application/ld\\+json">(.*?)</script>',html)[1])
                self.assertIn('noindex',html)
        self.assertEqual(len(ET.fromstring(self.client.get('/sitemap.xml').content)),24)
        self.assertEqual(self.client.get('/es-mx/foo/').status_code,404)
    def test_contact(self):
        url='/es-mx/contacto/'
        data=dict(name='Prueba',email='a@example.com',message='Test',topic='pilot')
        self.assertEqual(Client(enforce_csrf_checks=True).post(url,data).status_code,403)
        self.client.post(url,data)
        self.assertFalse(Lead.objects.exists())
        data['consent']='on'
        self.assertEqual(self.client.post(url,data).status_code,302)
        self.assertEqual(Lead.objects.count(),1)
    def test_cms(self):
        self.assertEqual(self.client.get('/admin/').status_code,302)
        self.client.force_login(User.objects.create_superuser('editor'))
        for model,extra in [(Case,dict(company='Test',sector='IT',line='Lab',service='Test',scope='x',method='x',stage='x',learning='x',featured='on')),(Insight,dict(category='Test',author='Test',bio='x',sources='x'))]:
            prefix='/admin/web/'+model.__name__.lower()+'/'
            data=dict(language='es-mx',slug='prueba',title='Prueba',summary='Texto',body='<script>bad()</script>',status='draft',published_0='2020-01-01',published_1='00:00:00',**extra)
            self.assertEqual(self.client.post(prefix+'add/',data).status_code,302)
            item=model.objects.get()
            edit=prefix+str(item.id)+'/change/'
            url=item.get_absolute_url()
            self.assertEqual(self.client.get(url).status_code,404)
            data['status']='review'
            self.assertEqual(self.client.post(edit,data).status_code,302)
            data['status']='live'
            if model==Case:
                self.assertEqual(self.client.post(edit,data).status_code,200)
                self.assertEqual(self.client.get(url).status_code,404)
                data.update(authorized='on',evidence='private')
            self.assertEqual(self.client.post(edit,data).status_code,302)
            r=self.client.get(url)
            self.assertContains(r,'Prueba')
            self.assertNotContains(r,'<script>bad')
            self.assertNotContains(r,'private')
            self.assertContains(self.client.get('/sitemap.xml'),url)
            self.assertContains(self.client.get(url.rsplit('prueba/',1)[0]+'?q=Prueba'),url)
            if model==Case:self.assertContains(self.client.get('/es-mx/'),url)
            data['status']='draft'
            self.client.post(edit,data)
            self.assertEqual(self.client.get(url).status_code,404)
