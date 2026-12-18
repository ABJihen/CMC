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
    'name': 'Stock Reporting',
    'version': '1.0',
    'category': 'Stock Reporting',
    'description': """
Adds a reporting menu in purchase reporting that computes stock values and other interesting indicators based on stock.
=============================================================================================================================

The wizard to launch the report has several options to help you get the data you need.
""",
    'author': 'Christine Confection',
    'depends': ['base','stock_cmc' ],
    'data': [
        'security/ir.model.access.csv',
        'security/stock_reporting_security.xml',
        'wizard/stock_reporting_view.xml',
        'stock_reporting_view.xml',
        'views/stock_value_category.xml',
        'views/report_product_qtybycateg_view.xml',
        'views/product_qty_by_categ.xml',
        'views/layout.xml',
        'report.xml',
        'data/parameter_data.xml'
        
    ],
    'test':[],
    'demo': [],
    'installable': True,
    'auto_install': False,
    'images': [],
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
