# -*- coding: utf-8 -*-
from openerp import http

# class PurchaseSynchronization(http.Controller):
#     @http.route('/purchase_synchronization/purchase_synchronization/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/purchase_synchronization/purchase_synchronization/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('purchase_synchronization.listing', {
#             'root': '/purchase_synchronization/purchase_synchronization',
#             'objects': http.request.env['purchase_synchronization.purchase_synchronization'].search([]),
#         })

#     @http.route('/purchase_synchronization/purchase_synchronization/objects/<model("purchase_synchronization.purchase_synchronization"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('purchase_synchronization.object', {
#             'object': obj
#         })