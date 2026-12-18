# -*- coding: utf-8 -*-
from openerp import http

# class AccountInvoiceGenerateQuotation(http.Controller):
#     @http.route('/account_invoice_generate_quotation/account_invoice_generate_quotation/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/account_invoice_generate_quotation/account_invoice_generate_quotation/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('account_invoice_generate_quotation.listing', {
#             'root': '/account_invoice_generate_quotation/account_invoice_generate_quotation',
#             'objects': http.request.env['account_invoice_generate_quotation.account_invoice_generate_quotation'].search([]),
#         })

#     @http.route('/account_invoice_generate_quotation/account_invoice_generate_quotation/objects/<model("account_invoice_generate_quotation.account_invoice_generate_quotation"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('account_invoice_generate_quotation.object', {
#             'object': obj
#         })