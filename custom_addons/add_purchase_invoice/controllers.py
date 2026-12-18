# -*- coding: utf-8 -*-
from openerp import http

# class AddPurchaseInvoice(http.Controller):
#     @http.route('/add_purchase_invoice/add_purchase_invoice/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/add_purchase_invoice/add_purchase_invoice/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('add_purchase_invoice.listing', {
#             'root': '/add_purchase_invoice/add_purchase_invoice',
#             'objects': http.request.env['add_purchase_invoice.add_purchase_invoice'].search([]),
#         })

#     @http.route('/add_purchase_invoice/add_purchase_invoice/objects/<model("add_purchase_invoice.add_purchase_invoice"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('add_purchase_invoice.object', {
#             'object': obj
#         })