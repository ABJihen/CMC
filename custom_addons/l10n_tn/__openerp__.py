# -*- encoding: utf-8 -*-
##############################################################################
#    
#    OpenERP, Open Source Management Solution
#    Copyright (c) 2010 kazacube (http://kazacube.com).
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
    "name" : "Tunisia Plan comptable général pour les sociétés",
    "version" : "1.0",
    'author': "Christine Confection",
    'website': "http://www.christineconfection.com","author" : "aymen",
    "category" : "Localisation/Account Charts",
    "description": "Ce module charge le modèle de plan de campte tunisien ",
    "depends" : ["base", "account"],
    "init_xml" : [],
    "update_xml" : ["types_de_comptes.xml","plan_tunisia.xml","taxes.xml","position_fiscale.xml","l10n-tn-wizard.xml"],
    "demo_xml" : [],
    "active": True,
    "installable": True,
    "category_id": 9,
    "auto_install": False,
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
