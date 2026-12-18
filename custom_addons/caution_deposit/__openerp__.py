# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    @authors: Ignacio Ibeas <ignacio@acysos.com>
#    Copyright (C) 2015  Acysos S.L.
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
    'name': 'Account Caution Deposit',
    'version': '1.0',
    'author': 'Christine Confection',
    'category': 'Account',
    'website': 'http://www.christineconfection.com',
    'images': [],
    'depends': ['account','currency_cmc','purchase_cmc'],
    'data': ['security/caution_security.xml',
             'security/ir.model.access.csv',
             'data/deposit_sequence.xml',
             'views/caution_deposit_view.xml',
             'report.xml',
             'views/report_cautiondeposit.xml',
             'views/report_cautionreturned.xml'],
    'js': [],
    'qweb': [],
    'css': [],
    'demo': [],
    'test': [],
    'installable': True,
    'auto_install': False,
}
