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


{
    'name': 'STOCK PICKING SERIAL NUMBER',
    'version': '1.0',
    'description': """
DESCRIPTION.
""",
    'author': "ABIDI Jihen",
    'depends': ['stock_quantity_confirmed_cmc','stock_cmc','report_qweb_bl_template_c','report_qweb_invoice_template_c','report_qweb_invoice_mail'],
    'data': [
       'views/stock_picking_view.xml',
       'views/report_stockpickingcmc.xml',
       'views/report_accountinvoicecmc.xml',
      
    ],
    'demo': [],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
