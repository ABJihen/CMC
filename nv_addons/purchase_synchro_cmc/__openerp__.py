# -*- coding: utf-8 -*-
{
    'name': "Purchase Synchro CMC",

    'summary': """
        Synchronize purchase with another Odoo database
        """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base','account','stock','purchase','purchase_synchronization'],

    # always loaded
    'data': [
        'security/purchase_synchro_security.xml',
        'security/ir.model.access.csv',
        'wizard/purchase_synchronize.xml',        
        'views/purchase_synchro.xml',
        'views/purchase_synchro_mail_template.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        
    ],
}