# -*- coding: utf-8 -*-
from openerp import http

# class DeclarationCmc(http.Controller):
#     @http.route('/declaration_cmc/declaration_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/declaration_cmc/declaration_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('declaration_cmc.listing', {
#             'root': '/declaration_cmc/declaration_cmc',
#             'objects': http.request.env['declaration_cmc.declaration_cmc'].search([]),
#         })

#     @http.route('/declaration_cmc/declaration_cmc/objects/<model("declaration_cmc.declaration_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('declaration_cmc.object', {
#             'object': obj
#         })