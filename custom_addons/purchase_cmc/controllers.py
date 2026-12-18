# -*- coding: utf-8 -*-
from openerp import http

# class PurchaseCmc(http.Controller):
#     @http.route('/purchase_cmc/purchase_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/purchase_cmc/purchase_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('purchase_cmc.listing', {
#             'root': '/purchase_cmc/purchase_cmc',
#             'objects': http.request.env['purchase_cmc.purchase_cmc'].search([]),
#         })

#     @http.route('/purchase_cmc/purchase_cmc/objects/<model("purchase_cmc.purchase_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('purchase_cmc.object', {
#             'object': obj
#         })