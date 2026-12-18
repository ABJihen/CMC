# -*- coding: utf-8 -*-
from openerp import http

# class SalesmanCmc(http.Controller):
#     @http.route('/salesman_cmc/salesman_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/salesman_cmc/salesman_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('salesman_cmc.listing', {
#             'root': '/salesman_cmc/salesman_cmc',
#             'objects': http.request.env['salesman_cmc.salesman_cmc'].search([]),
#         })

#     @http.route('/salesman_cmc/salesman_cmc/objects/<model("salesman_cmc.salesman_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('salesman_cmc.object', {
#             'object': obj
#         })