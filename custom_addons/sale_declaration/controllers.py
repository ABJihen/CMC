# -*- coding: utf-8 -*-
from openerp import http

# class sale_declaration(http.Controller):
#     @http.route('/sale_declaration/sale_declaration/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/sale_declaration/sale_declaration/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('sale_declaration.listing', {
#             'root': '/sale_declaration/sale_declaration',
#             'objects': http.request.env['sale_declaration.sale_declaration'].search([]),
#         })

#     @http.route('/sale_declaration/sale_declaration/objects/<model("sale_declaration.sale_declaration"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('sale_declaration.object', {
#             'object': obj
#         })
