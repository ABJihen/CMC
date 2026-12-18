# -*- coding: utf-8 -*-
##############################################################################
#
#    Tech-Receptives Solutions Pvt. Ltd.
#    Copyright (C) 2009-TODAY Tech-Receptives(<http://www.tech-receptives.com>).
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
    'name': "Invoice Auto Send Mail",
    'version': "1.0",
    'description': """
        Invoice Auto Send Mail
    """,
    'depends': ['web','account','stock','account_cancel','account_invoice_cmc','partner_cmc'],
    'website' : "http://www.cmctunisia.com",
    'author': "ABIDI Jihen",
    'data': [
        'views/account_invoice.xml',
        'views/res_partner.xml',
            ],
    'js': [],
    'qweb': [],
    'css' : [],
    'installable': True,
    'auto_install': False,
    'application': True,

}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
