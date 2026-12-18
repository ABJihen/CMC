# -*- coding: utf-8 -*-
from openerp import http

# class BankEngagment(http.Controller):
#     @http.route('/bank_engagment/bank_engagment/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bank_engagment/bank_engagment/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('bank_engagment.listing', {
#             'root': '/bank_engagment/bank_engagment',
#             'objects': http.request.env['bank_engagment.bank_engagment'].search([]),
#         })

#     @http.route('/bank_engagment/bank_engagment/objects/<model("bank_engagment.bank_engagment"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bank_engagment.object', {
#             'object': obj
#         })