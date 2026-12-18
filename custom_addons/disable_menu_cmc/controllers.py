# -*- coding: utf-8 -*-
from openerp import http

# class DisableMenuCmc(http.Controller):
#     @http.route('/disable_menu_cmc/disable_menu_cmc/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/disable_menu_cmc/disable_menu_cmc/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('disable_menu_cmc.listing', {
#             'root': '/disable_menu_cmc/disable_menu_cmc',
#             'objects': http.request.env['disable_menu_cmc.disable_menu_cmc'].search([]),
#         })

#     @http.route('/disable_menu_cmc/disable_menu_cmc/objects/<model("disable_menu_cmc.disable_menu_cmc"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('disable_menu_cmc.object', {
#             'object': obj
#         })