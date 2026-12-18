# -*- coding: utf-8 -*-
from openerp import http

# class SaleCmc(http.Controller):
#     @http.route('/sale_cmc/sale_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/sale_cmc/sale_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('sale_cmc.listing', {
#             'root': '/sale_cmc/sale_cmc',
#             'objects': http.request.env['sale_cmc.sale_cmc'].search([]),
#         })

#     @http.route('/sale_cmc/sale_cmc/objects/<model("sale_cmc.sale_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('sale_cmc.object', {
#             'object': obj
#         })