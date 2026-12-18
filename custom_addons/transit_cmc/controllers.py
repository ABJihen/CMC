# -*- coding: utf-8 -*-
from openerp import http

# class TransitCmc(http.Controller):
#     @http.route('/transit_cmc/transit_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/transit_cmc/transit_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('transit_cmc.listing', {
#             'root': '/transit_cmc/transit_cmc',
#             'objects': http.request.env['transit_cmc.transit_cmc'].search([]),
#         })

#     @http.route('/transit_cmc/transit_cmc/objects/<model("transit_cmc.transit_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('transit_cmc.object', {
#             'object': obj
#         })