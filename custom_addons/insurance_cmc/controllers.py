# -*- coding: utf-8 -*-
from openerp import http

# class InsuranceCmc(http.Controller):
#     @http.route('/insurance_cmc/insurance_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/insurance_cmc/insurance_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('insurance_cmc.listing', {
#             'root': '/insurance_cmc/insurance_cmc',
#             'objects': http.request.env['insurance_cmc.insurance_cmc'].search([]),
#         })

#     @http.route('/insurance_cmc/insurance_cmc/objects/<model("insurance_cmc.insurance_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('insurance_cmc.object', {
#             'object': obj
#         })