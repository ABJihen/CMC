# -*- coding: utf-8 -*-
##############################################################################
#
#    Copyright (C) 2018 8Bits Software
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
    'name': 'Product WebCam Photo',
    'description': 'Enable product take a photo from webcam',
    'version': '8.0.0.1',
    'author': 'ABIDI Jihen',
    'depends': [
        'base',
        'web',
        'product'
    ],
    'data': [
        'product_template_webcam.xml'
    ],
    'qweb': [
        'static/src/xml/*.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}
