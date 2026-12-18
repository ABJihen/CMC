# -*- coding: utf-8 -*-

from openerp import models, fields, api, _
import xmlrpclib
import ssl
import datetime
import time
from openerp import models, fields, api, _
import openerp.addons.decimal_precision as dp
from openerp.osv import expression,osv
from openerp.exceptions import Warning
import sys
from datetime import date, timedelta
reload(sys)
sys.setdefaultencoding("utf-8")
import logging
logging.basicConfig(level=logging.exception)
_logger = logging.getLogger(__name__)
from openerp.tools.float_utils import float_round




class product_category(models.Model):
    _inherit = "product.category"
 
   
    @api.multi
    def category_synchronize(self):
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
                                                           [[['code', '=', self.code]]], {
                                                               'fields': [ 'name','id'],
                                                               'limit': 1})
                    # search the uom_id
                    if self.parent_id:
                        parent_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.category',
                                                               'search_read',
                                                               [[['code', '=', self.parent_id.code]]], {
                                                                   'fields': [ 'name','id'],
                                                                   'limit': 1})

                
                  
                    if categ_ids:
                        if not self.parent_id or parent_ids:
                            categ_id = target_connection.execute_kw(db_target, uid_target, password_target,
                                                                      'product.category',
                                                                      'write',
                                                                      [[categ_ids[0]['id']],
                                                                       {
                                                                           'name': self.name,
                                                                           'type': self.type,
                                                                           'parent_id': self.parent_id and parent_ids[0]['id'] or '',
                                                                           'classe': self.classe,
                                                                           'code_ngp': self.code_ngp,
                                                                           'colis': self.colis,
                                                                           'poids': self.poids,

                                                                       }])

                            message =  message + str(srv) + _(" : the category ") + str(self.name) + _(" has been updated in the server \n")
                        else:
                            message = message + _(" Verify the parent category") + _("\n")
                            
                    elif not categ_ids :
                        if not self.parent_id or parent_ids:
                            categ_id = target_connection.execute_kw(db_target, uid_target, password_target, 'product.category',
                                                                      'create', [{
                                                                            'name': self.name,
                                                                            'type': self.type,
                                                                            'parent_id': self.parent_id and parent_ids[0]['id'] or '',
                                                                            'classe': self.classe,
                                                                            'code_ngp': self.code_ngp,
                                                                            'colis': self.colis,
                                                                            'poids': self.poids,
                                                                            'code': self.code,
                                                                       
                                }])
                            message =  message + str(srv)+ _(" : the category ") + str(self.name) + _(" has been created in the server \n")
                        else:
                            message = message + _(" Verify the parent category") + _("\n")

                    else:
                        message = message + str(srv)+ _(" : Pas de connexion") + _("\n")


                except Exception, e:
                    message = message + (_("%s") % e)
                    raise Warning(_("Unable to create category. 'Error: %s'") % e)

            except Exception, e1:
                message = message + (_("%s") % e1)
                _logger.exception("Fatal error in main loop")
            finally:
                message = message

        raise osv.except_osv(_('Alert!'), _(
                '%s .' % (message)))
        
        
    '''@api.model
    def auto_category_synchronize(self):
        categories = self.env['product.category'].search(['|',('create_date','>=', date(date.today().year, date.today().month, date.today().day - 1).isoformat()),
                                                              ('write_date','>=', date(date.today().year, date.today().month, date.today().day - 1).isoformat())])
        _logger.exception("CATEG :%s", date(date.today().year, date.today().month, date.today().day - 1).isoformat())
        
        _logger.exception("CATEG :%s", categories)'''