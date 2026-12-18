# -*- coding: utf-8 -*-
##############################################################################
#
#    Odoo, Open Source Management Solution
#
#    Copyright (c) 2009-2016 Noviat nv/sa (www.noviat.com).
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
    'name': 'PARTNER TURNOVER XLSX',
    'version': '8.0.1.0.1',
    'license': 'AGPL-3',
    'author': 'ABIDI Jihen',
    'category': 'Accounting & Finance',
    'depends': ['account','accounting_reporting','titre_domiciliation','report_xlsx'],
    'data': [
        'views/res_partner_view.xml',
        'wizard/partner_turnover_xlsx_wizard_view.xml',
        'security/ir.model.access.csv',
    ],
}
