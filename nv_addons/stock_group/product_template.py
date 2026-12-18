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
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)


class product_template(models.Model):
    _inherit = "product.template"

 
    @api.multi
    def product_group_stock(self):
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
                    
                    # search the product and update or create if not exist
                    products = target_connection.execute_kw(db_target, uid_target, password_target, 'product.template',
                                                            'search_read',
                                                            [[['default_code', '=', self.default_code],['active', '=', True]]],
                                                            {'fields': ['default_code'],
                                                             'limit': 1})

                    _logger.info('products: %s', products)
                    
                    if products:
                        product_qty = target_connection.execute_kw(db_target, uid_target, password_target,
                                                                  'product.template',
                                                                   'get_product_qty',
                                                                   [products[0]['id']], 
                                                                   {})
                                                                  
                        _logger.info('product_qtyy: %s', product_qty)
                        message =  message + str(srv) + _(" : quantity in stock of ") + str(self.default_code) + _(" is ") + str(product_qty) + _(" \n")
                    else:
                        
                        message =  message + str(srv)+ _(" : the product ") + str(self.default_code) + _(" dosen't exist in the server \n")
                


                except Exception, e:
                    message = message + (_("%s") % e)
                    raise Warning(_("Unable to consult product. 'Error: %s'") % e)

            except Exception, e1:
                message = message + (_("%s") % e1)
                _logger.exception("Fatal error in main loop")
            finally:
                message = message

        raise osv.except_osv(_('Alert!'), _(
                '%s .' % (message)))
