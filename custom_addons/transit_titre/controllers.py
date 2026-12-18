# -*- coding: utf-8 -*-
from openerp import http

# class TransitTitre(http.Controller):
#     @http.route('/transit_titre/transit_titre/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/transit_titre/transit_titre/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('transit_titre.listing', {
#             'root': '/transit_titre/transit_titre',
#             'objects': http.request.env['transit_titre.transit_titre'].search([]),
#         })

#     @http.route('/transit_titre/transit_titre/objects/<model("transit_titre.transit_titre"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('transit_titre.object', {
#             'object': obj
#         })