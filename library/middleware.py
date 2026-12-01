from django.utils import translation


class AdminEnglishMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/admin/'):
            old_lang = translation.get_language()
            translation.activate('en')
            request.LANGUAGE_CODE = 'en'
            try:
                response = self.get_response(request)
            finally:
                if old_lang:
                    translation.activate(old_lang)
                else:
                    translation.deactivate()
            return response

        return self.get_response(request)
