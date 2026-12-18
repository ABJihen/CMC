# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2015  Delta Comm LLC (<http://www.delta-comm.ge>).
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

from openerp import models, fields, api
from openerp.tools.translate import _


class purchase_order(models.Model):
    _name = 'purchase.order'
    _inherit = 'purchase.order'
    
    PURCHASE_TYPE_SELECTION = [
            (1, _('Exploitation')),
            (2, _('Insured')),
            (3, _('Transport')),
            (4, _('Various Consumption'))
            ]
    
    purchase_type = fields.Selection(PURCHASE_TYPE_SELECTION, 
            string='Purchase Type',
            states={
                'confirmed':[('readonly',True)], 
                'approved':[('readonly',True)],
                'done':[('readonly',True)]},
            default=1)

purchase_order()


# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:

