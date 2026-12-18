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
    'name': 'Key Performance',
    'version': '1.0',
    'author': 'Christine Confection',
    'category': 'Account',
    'website': 'http://www.christineconfection.com',
    'images': [],
    'depends': ['base','accounting_reporting'],
    'data': [
        'security/key_performance_security.xml',
        'security/ir.model.access.csv',
        'views/key_performance_view.xml',
        'views/key_performance.xml',
	'views/key_view.xml',
        'wizard/key_performance.xml',
                   
             ],
    'js': [],
    'qweb': [],
    'css': [],
    'demo': [],
    'test': [],
    'installable': True,
    'auto_install': False,
}
