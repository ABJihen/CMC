# -*- coding: utf-8 -*-
{
    'name': "Transit Titre Attachments",

    'summary': """
        Update TITRE""",

    'description': """
    """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['transit_titre_update_bis','indicators'],

    # always loaded
    'data': [
        #'security/transit_titre_security.xml',
        #'security/ir.model.access.csv',
        'views/transit_titre_view.xml',
        'wizard/titre_attach_wiz_view.xml',
        'wizard/titre_attach_save_wizard_view.xml',
        'views/titre_attach_reporting_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        #'demo.xml',
    ],
}