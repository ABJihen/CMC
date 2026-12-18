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
    'name': 'Accounting Reporting',
    'version': '1.0',
    'description': """
Adds a reporting menu in accounting.
=============================================================================================================================

The wizard to launch the report has several options to help you get the data you need.
""",
    'author': "Christine Confection",
    'depends': ['account','purchase','salesman_cmc','product_cmc','partner_cmc','report_xls','purchase_cmc'],
    'data': [
        'security/accounting_reporting_security.xml',
        #'security/ir.model.access.csv',    
        'wizard/accounting_reporting_view.xml',
        'views/accounting_reporting_view.xml',
        'views/report_turnoverspecial_category.xml',
        'views/report.xml'
      
    ],
    'demo': [],
    'installable': True,
    'auto_install': False,
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
