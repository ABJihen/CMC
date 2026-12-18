# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
_logger = logging.getLogger(__name__)




class product_template(models.Model):
    _inherit = "product.template"


    @api.multi
    def product_synchronize(self):
        parameter_obj = self.env['ir.config_parameter']
        srv = parameter_obj.get_param('name_distant_server')
        servers = srv.split(',')
        message = _(" ")

        for srv in servers:

            target_servers = self.env['purchase.synchronization.target.server'].search_read(
                [('name', '=', srv)])
            if not target_servers:
                raise osv.except_osv(_('Target server not found!'),
                                     _('Target server not configured for SERVER %s.' % srv))

            host_target = target_servers[0]['host']
            port_target = int(target_servers[0]['port'])
            db_target = target_servers[0]['db_name']
            username_target = target_servers[0]['user']
            password_target = target_servers[0]['password']

            try:
                if (port_target):
                    url1_target = '%s:%d/xmlrpc/2/common' % (host_target, port_target)
                    url2_target = '%s:%d/xmlrpc/2/object' % (host_target, port_target)
                else:
                    url1_target = '%s/xmlrpc/2/common' % (host_target)
                    url2_target = '%s/xmlrpc/2/object' % (host_target)
                if ('https' in host_target):
                    ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                    common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False,
                                                          context=ssl._create_unverified_context())
                    uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                    target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False,
                                                              context=ssl._create_unverified_context())
                else:
                    common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
                    uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                    target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)

            except Exception, e:
                raise Warning(_("Unable to Connect to Database. 'Error: %s'") % e)

            try:
                try:
                    # search the categ_id
                    categ_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.category',
                                                           'search_read',
                                                           [[['name', '=', self.categ_id.name]]], {
                                                               'fields': [ 'name','id'],
                                                               'limit': 1})
                    #_logger.info('self.categ_id.name: %s', self.categ_id.name)
                    #_logger.info('categ_ids: %s', categ_ids)
                    
                    
                    # search the uom_id
                    uom_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                           'search_read',
                                                           [[['name', '=', self.uom_id.name],['active', '=', True]]], {
                                                               'fields': ['display_name', 'name', 'rounding', 'uom_type',
                                                                          'factor', 'active', 'category_id'],
                                                               'limit': 1})
                    #_logger.info('self.uom_id.name: %s', self.uom_id.name)
                    #_logger.info('uom_ids: %s', uom_ids)
                    # search the uom_po_ids
                    uom_po_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                              'search_read',
                                                              [[['name', '=', self.uom_po_id.name]]], {
                                                                  'fields': ['display_name', 'name', 'rounding', 'uom_type',
                                                                             'factor', 'active', 'category_id'],
                                                                  'limit': 1})
                    #_logger.info('self.uom_po_id.name: %s', self.uom_po_id.name)
                    #_logger.info('uom_po_ids: %s', uom_po_ids)
                    
                    if self.product_brand_id:
                        brand_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.brand',
                                                           'search_read',
                                                           [[['name', '=', self.product_brand_id.name]]], {
                                                               'fields': [ 'name','id'],
                                                               'limit': 1})
                        #_logger.info('self.categ_id.name: %s', self.categ_id.name)
                        #_logger.info('categ_ids: %s', categ_ids)

                    # search the product and update or create if not exist
                    products = target_connection.execute_kw(db_target, uid_target, password_target, 'product.template',
                                                            'search_read',
                                                            [[['default_code', '=', self.default_code],['active', '=', True]]],
                                                            {'fields': ['default_code', 'baracode_cmc', ],
                                                             'limit': 1})

                  
                    if uom_po_ids and uom_ids and categ_ids:
                        if not self.product_brand_id:
                            if products:
                                product_id = target_connection.execute_kw(db_target, uid_target, password_target,
                                                                          'product.template',
                                                                          'write',
                                                                          [[products[0]['id']],
                                                                           {
    
                                                                               'active': self.active,
                                                                               'baracode_cmc': self.baracode_cmc,
                                                                               'cost_method': self.cost_method,
                                                                               'sale_ok': self.sale_ok,
                                                                               'categ_id': categ_ids[0]['id'],
                                                                               'type': self.type,
                                                                               'uom_id': uom_ids[0]['id'],
                                                                               'uom_po_id': uom_po_ids[0]['id'],
                                                                               'currency_list_price': self.currency_list_price,
                                                                               'default_code': self.default_code,
                                                                               'description': self.description,
                                                                               'name': self.name,
                                                                               'purchase_ok': self.purchase_ok,
    
                                                                           }])
    
                                message =  message + str(srv) + _(" : the product ") + str(self.name) + _(" has been updated in the server \n")
                            else:
                                product_id = target_connection.execute_kw(db_target, uid_target, password_target, 'product.template',
                                                                          'create', [{
                                        'active': self.active,
                                        'baracode_cmc': self.baracode_cmc,
                                        'cost_method': self.cost_method,
                                        'sale_ok': self.sale_ok,
                                        'categ_id': categ_ids[0]['id'],
                                        'type': self.type,
                                        'uom_id': uom_ids[0]['id'],
                                        'uom_po_id': uom_po_ids[0]['id'],
                                        'currency_list_price': self.currency_list_price,
                                        'default_code': self.default_code,
                                        'description': self.description,
                                        'name': self.name,
                                        'purchase_ok': self.purchase_ok,
    
                                    }])
                                message =  message + str(srv)+ _(" : the product ") + str(self.name) + _(" has been created in the server \n")
                        else:
                            if brand_ids:
                                if products:
                                    product_id = target_connection.execute_kw(db_target, uid_target, password_target,
                                                                              'product.template',
                                                                              'write',
                                                                              [[products[0]['id']],
                                                                               {
        
                                                                                   'active': self.active,
                                                                                   'baracode_cmc': self.baracode_cmc,
                                                                                   'cost_method': self.cost_method,
                                                                                   'sale_ok': self.sale_ok,
                                                                                   'categ_id': categ_ids[0]['id'],
                                                                                   'type': self.type,
                                                                                   'uom_id': uom_ids[0]['id'],
                                                                                   'uom_po_id': uom_po_ids[0]['id'],
                                                                                   'product_brand_id': brand_ids[0]['id'],
                                                                                   'currency_list_price': self.currency_list_price,
                                                                                   'default_code': self.default_code,
                                                                                   'description': self.description,
                                                                                   'name': self.name,
                                                                                   'purchase_ok': self.purchase_ok,
        
                                                                               }])
        
                                    message =  message + str(srv) + _(" : the product ") + str(self.name) + _(" has been updated in the server \n")
                                else:
                                    product_id = target_connection.execute_kw(db_target, uid_target, password_target, 'product.template',
                                                                              'create', [{
                                            'active': self.active,
                                            'baracode_cmc': self.baracode_cmc,
                                            'cost_method': self.cost_method,
                                            'sale_ok': self.sale_ok,
                                            'categ_id': categ_ids[0]['id'],
                                            'type': self.type,
                                            'uom_id': uom_ids[0]['id'],
                                            'uom_po_id': uom_po_ids[0]['id'],
                                            'product_brand_id': brand_ids[0]['id'],
                                            'currency_list_price': self.currency_list_price,
                                            'default_code': self.default_code,
                                            'description': self.description,
                                            'name': self.name,
                                            'purchase_ok': self.purchase_ok,
        
                                        }])
                                    message =  message + str(srv)+ _(" : the product ") + str(self.name) + _(" has been created in the server \n")
                                
                                
                            else:
                                message = message + _(" Verify the product brand") + _("\n")
                    
                    elif not uom_po_ids and not uom_ids and not categ_ids:
                        message = message + _(" Verify the product unit and the product category") + _("\n")

                    else:
                        message = message + str(srv)+ _(" : Pas de connexion") + _("\n")


                except Exception, e:
                    message = message + (_("%s") % e)
                    raise Warning(_("Unable to create product. 'Error: %s'") % e)

            except Exception, e1:
                message = message + (_("%s") % e1)
                #_logger.exception("Fatal error in main loop")
            finally:
                message = message

        raise osv.except_osv(_('Alert!'), _(
                '%s .' % (message)))


    