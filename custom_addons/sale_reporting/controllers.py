# -*- coding: utf-8 -*-
from openerp import http

# class PartnerCmc(http.Controller):
#     @http.route('/partner_cmc/partner_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/partner_cmc/partner_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('partner_cmc.listing', {
#             'root': '/partner_cmc/partner_cmc',
#             'objects': http.request.env['partner_cmc.partner_cmc'].search([]),
#         })

#     @http.route('/partner_cmc/partner_cmc/objects/<model("partner_cmc.partner_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('partner_cmc.object', {
#             'object': obj
#         })