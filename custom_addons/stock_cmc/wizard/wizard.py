
# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################
from openerp import models, tools, fields, api, _




class type_declaration_wizard(models.TransientModel):
    """ To change type declaration"""

    _name = 'type.declaration.wizard'
    _description = "Change type declaration"

    type_declaration = fields.Selection([('fin_mois', 'Fin du mois'),('directe', 'Directe'), ('not_declaration', 'Not declaration')], string='Type de declaration',  select=True, )

    @api.multi
    def change_type_declaration(self):
        if self.type_declaration:
            picking = self.env['stock.picking'].browse(self.env.context.get('active_ids'))
            picking.type_declaration=self.type_declaration
