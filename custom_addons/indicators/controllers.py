# -*- coding: utf-8 -*-
from openerp import http

# class Indicators(http.Controller):
#     @http.route('/indicators/indicators/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/indicators/indicators/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('indicators.listing', {
#             'root': '/indicators/indicators',
#             'objects': http.request.env['indicators.indicators'].search([]),
#         })

#     @http.route('/indicators/indicators/objects/<model("indicators.indicators"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('indicators.object', {
#             'object': obj
#         })