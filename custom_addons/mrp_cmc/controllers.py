# -*- coding: utf-8 -*-
from openerp import http

# class MrpCmc(http.Controller):
#     @http.route('/mrp_cmc/mrp_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/mrp_cmc/mrp_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('mrp_cmc.listing', {
#             'root': '/mrp_cmc/mrp_cmc',
#             'objects': http.request.env['mrp_cmc.mrp_cmc'].search([]),
#         })

#     @http.route('/mrp_cmc/mrp_cmc/objects/<model("mrp_cmc.mrp_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mrp_cmc.object', {
#             'object': obj
#         })