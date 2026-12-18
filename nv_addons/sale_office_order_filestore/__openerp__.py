# -*- coding: utf-8 -*-
{
    'name': "Saisi CMD Binaire to Filestore",

    'summary': """
        enregistrer le fichier pour saisi CMD dans le filestore et non pas dans la base
       """,

    'author': "ABIDI Jihen",
    'website': "http://www.cmctunisia.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/master/openerp/addons/base/module/module_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['sale_office_order'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        
        'views/sale_office_order_view.xml',
        'views/save_file_wizard_view.xml',
      
    ],
    # only loaded in demonstration mode
    'demo': [
       
    ],
    'css': ['static/src/css/sale_office_order.css'],
}