# -*- coding: utf-8 -*-
from openerp import http

# class AccountInvoiceCmc(http.Controller):
#     @http.route('/account_invoice_cmc/account_invoice_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/account_invoice_cmc/account_invoice_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('account_invoice_cmc.listing', {
#             'root': '/account_invoice_cmc/account_invoice_cmc',
#             'objects': http.request.env['account_invoice_cmc.account_invoice_cmc'].search([]),
#         })

#     @http.route('/account_invoice_cmc/account_invoice_cmc/objects/<model("account_invoice_cmc.account_invoice_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('account_invoice_cmc.object', {
#             'object': obj
#         })