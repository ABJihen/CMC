# -*- coding: utf-8 -*-
from openerp import http

# class ProductCmc(http.Controller):
#     @http.route('/product_cmc/product_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/product_cmc/product_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('product_cmc.listing', {
#             'root': '/product_cmc/product_cmc',
#             'objects': http.request.env['product_cmc.product_cmc'].search([]),
#         })

#     @http.route('/product_cmc/product_cmc/objects/<model("product_cmc.product_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('product_cmc.object', {
#             'object': obj
#         })