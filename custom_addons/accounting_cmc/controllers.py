# -*- coding: utf-8 -*-
from openerp import http

# class AccountingCmc(http.Controller):
#     @http.route('/accounting_cmc/accounting_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/accounting_cmc/accounting_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('accounting_cmc.listing', {
#             'root': '/accounting_cmc/accounting_cmc',
#             'objects': http.request.env['accounting_cmc.accounting_cmc'].search([]),
#         })

#     @http.route('/accounting_cmc/accounting_cmc/objects/<model("accounting_cmc.accounting_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('accounting_cmc.object', {
#             'object': obj
#         })