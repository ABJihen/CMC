# -*- coding: utf-8 -*-
from openerp import http

# class BankCash(http.Controller):
#     @http.route('/bank_cash/bank_cash/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bank_cash/bank_cash/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('bank_cash.listing', {
#             'root': '/bank_cash/bank_cash',
#             'objects': http.request.env['bank_cash.bank_cash'].search([]),
#         })

#     @http.route('/bank_cash/bank_cash/objects/<model("bank_cash.bank_cash"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bank_cash.object', {
#             'object': obj
#         })