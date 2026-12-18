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
logging.basicConfig(level=logging.exception)
logger = logging.getLogger(__name__)


class product_product(models.Model):
    _inherit = "product.product"

    @api.one
    def _compute_incoming_order_qty(self):
        qty = 0.0

        purchase_order_lines = self.env['purchase.order.line'].search(
                [('product_id', '=', self.id),
                 ('order_id.state', 'in', ('confirmed', 'approved'))])
        for line in purchase_order_lines:
            qty = qty + line.product_qty
        self.incoming_order_qty = qty

    @api.one
    def _compute_forecasted_qty(self):
        self.forecasted_qty = self.qty_available + self.incoming_order_qty + self.outgoing_qty
        
    @api.one
    def _get_last_inventory_date(self):
        last_date_id=self.env['report.stock.lines.date'].search([('product_id','=',self.id)])
        self.last_inventory_date=last_date_id.date

        
    incoming_order_qty = fields.Float(string='Incoming/Order', compute='_compute_incoming_order_qty')
    forecasted_qty = fields.Float(string='Forcasted Quantity', compute='_compute_forecasted_qty')
    last_inventory_date = fields.Datetime(compute='_get_last_inventory_date', string='Last Inventory Date')



    @api.one
    @api.constrains('default_code')
    def _check_unique_default_code(self):
        product_exist = self.search([('default_code', '=', self.default_code)])
        if len(product_exist) > 1:
            raise ValueError(_("The reference of the product must be unique !"))
    # old api
    def copy(self, cr, uid, id, default=None, context=None):
        if context is None:
            context = {}

        if default is None:
            default = {}

        product = self.browse(cr, uid, id, context)
        if context.get('variant'):
            # if we copy a variant or create one, we keep the same template
            default['product_tmpl_id'] = product.product_tmpl_id.id

        default['name'] = _("%s (COPY)") % (product.name,)

        default['default_code'] = _("%s (COPY)") % (product.default_code,)

        return super(product_product, self).copy(cr, uid, id, default=default, context=context)

    # old api
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []

        def _name_get(d):
            name = d.get('name', '')
            code = context.get('display_default_code', True) and d.get('default_code', False) or False
            if code:
                name = '[%s] %s ' % (code, name)
            return (d['id'], name)

        # all user don't have access to seller and partner
        # check access and use superuser
        self.check_access_rights(cr, user, "read")
        self.check_access_rule(cr, user, ids, "read", context=context)

        result = []
        for product in self.browse(cr, user, ids, context=context):
            variant = ", ".join([v.name for v in product.attribute_value_ids])
            name = variant and "%s (%s)" % (product.name, variant) or product.name
            mydict = {
                'id': product.id,
                'name': name,
                'default_code': product.default_code,
            }
            result.append(_name_get(mydict))

        return result


    def create(self, cr, uid, vals, context=None):
        if context is None:
            context = {}
        ctx = dict(context or {}, create_product_product=True)
        if 'active_id' in ctx.keys():
            raise Warning(_("a variant already exist"))
        return super(product_product, self).create(cr, uid, vals, context=ctx)

class product_category(models.Model):
    _name = "product.category"
    _inherit = ["product.category", "mail.thread"]
    _order = "parent_right"

    code_ngp = fields.Char(string='Code NGP', size=60)
    classe = fields.Boolean(string='Classe', track_visibility='onchange')
    poids = fields.Float(string='Poids par colis (KG)', track_visibility='onchange')
    colis = fields.Float(string='Unite par colis', track_visibility='onchange')


class product_template(models.Model):
    _inherit = "product.template"

    @api.one
    @api.depends('categ_id')
    def _compute_class(self):
        classe = self.categ_id
        test = 1
        while test == 1:
            if classe.parent_id:
                classe = classe.parent_id
            else:
                test = 2
        self.classe = classe

    @api.one
    def _compute_incoming_order_qty(self):
        qty = 0.0
        if self.product_variant_ids:
            purchase_order_lines = self.env['purchase.order.line'].search(
                [('product_id', 'in', self.product_variant_ids.ids),
                 ('order_id.state', 'in', ('confirmed', 'approved'))])
            for line in purchase_order_lines:
                qty = qty + line.product_qty
        self.incoming_order_qty = qty

    @api.one
    def _compute_forecasted_qty(self):
        self.forecasted_qty = self.qty_available + self.incoming_order_qty + self.outgoing_qty

    @api.model
    def _default_company_currency_id(self):
        return self.company_id.currency_id.id

    @api.one
    @api.depends('categ_id','categ_id.parent_id','categ_id.code_ngp')
    def _get_code_ngp(self):
        categ=self.categ_id
        code_ngp=categ.code_ngp
        if(not code_ngp and categ.parent_id):
            code_ngp=categ.parent_id.code_ngp
            if(not code_ngp and categ.parent_id.parent_id):
                code_ngp=categ.parent_id.parent_id.code_ngp
                if(not code_ngp and categ.parent_id.parent_id.parent_id):
                    code_ngp=categ.parent_id.parent_id.parent_id.code_ngp
                    if(not code_ngp and categ.parent_id.parent_id.parent_id.parent_id):
                        code_ngp=categ.parent_id.parent_id.parent_id.parent_id.code_ngp
                        if(not code_ngp and categ.parent_id.parent_id.parent_id.parent_id.parent_id):
                            code_ngp=categ.parent_id.parent_id.parent_id.parent_id.parent_id.code_ngp
        self.code_ngp=code_ngp


    @api.one
    def _get_last_purchase_price(self):
        date_invoice=time.strftime('2016-01-01')
        products = self.env['product.product'].search([('product_tmpl_id','=',self.id)])
        for product in products:

            sqlstr=""" SELECT   line.prix_revient_unitaire
                            FROM
                                account_invoice_line line,
                                account_invoice inv
                            WHERE line.invoice_id=inv.id and (inv.state='open' or inv.state='paid') and inv.type='in_invoice' and line.product_id = %s
                            and inv.date_invoice>=%s
                            ORDER BY inv.date_invoice DESC
                """
            self._cr.execute(sqlstr, (product.id,date_invoice))
            t=self._cr.fetchall()
            for i in t:
                self.last_purchase_price = i[0] and i[0] or 0.0
                break;


    baracode_cmc = fields.Char(string='CMC Barcode', copy=False, size=20,
                               default=lambda self: self.env['ir.sequence'].get('seq.number.baracode'),
                               help="CMC International Article Number used for product identification.")
    stock_min = fields.Float(string='Stock Min', copy=False, track_visibility='onchange')
    stock_security = fields.Float(string='Stock Security', copy=False, track_visibility='onchange')

    company_sale_currency_id = fields.Many2one('res.currency', string='company Sale currency',
                                               related='company_id.sale_price_currency_id', readonly=True)
    code_ngp = fields.Char(string='Code NGP', compute='_get_code_ngp', readonly=True, store=True)
    company_currency_id = fields.Many2one('res.currency', string='company currency',
                                          default=_default_company_currency_id, related='company_id.currency_id',
                                          readonly=True)

    classe = fields.Many2one('product.category', compute='_compute_class', string="Class", store=True, copy=False)
    incoming_order_qty = fields.Float(string='Incoming/Order', compute='_compute_incoming_order_qty')
    forecasted_qty = fields.Float(string='Forcasted Quantity', compute='_compute_forecasted_qty')

    standard_price = fields.Float(track_visibility='onchange')
    purchase_cost_price = fields.Float(string='Purchase Cost Price', default=0,
                                       digits=dp.get_precision('Product Price'),
                                       track_visibility='onchange', copy=False)
    cost_method = fields.Selection(
        [('average', 'Average Price'), ('standard', 'Standard Price'), ('real', 'Real Price')], company_dependent=True,
        default='average')
    list_price = fields.Float(default=0.0, copy=False)
    loc_rack = fields.Char('Rack', size=16, copy=False)
    last_purchase_price = fields.Float(compute='_get_last_purchase_price',digits=dp.get_precision('Product Price'), string="Last purchase price")

    name= fields.Char('Name', translate=False)
    description= fields.Text('Description', translate=False)
    description_purchase= fields.Text('Purchase Description', translate=False)
    description_sale= fields.Text('Sale Description', translate=False)


    # old api
    def _remove_translations(self, cr, uid, ids=None, context=None):
        """Remove translations from name and description field"""

        # all fields for which we remove the translation
        fields_to_translate = [
            'name',
            'description',
            'description_purchase',
            'description_sale'
        ]
        for field in fields_to_translate:
            # copy German translations into product.template
            sql = """UPDATE product_template product
                        SET %(field)s =
                            COALESCE((
                                    SELECT value
                                        FROM ir_translation trans
                                        WHERE trans.lang = 'fr_FR'
                                           AND trans.name = 'product.template,%(field)s'
                                           AND trans.type = 'model'
                                           AND product.id = trans.res_id
                                           AND value!=''
                                           AND value IS NOT NULL
                                           ORDER BY trans.id DESC
                                           LIMIT 1
                                     ), %(field)s)""" % {'field': field}
            cr.execute(sql)

            #delete German translations
            sql = """DELETE FROM ir_translation
                           WHERE lang = 'fr_FR'
                             AND name = 'product.template,%(field)s'
                             AND type = 'model'""" % {'field': field}
            cr.execute(sql)
        return True

    @api.one
    @api.constrains('baracode_cmc')
    def _check_unique_baracode_cmc(self):
        product_exist = self.search([('baracode_cmc', '=', self.baracode_cmc)])
        if len(product_exist) > 1:
            raise ValueError(_("The baracode must be unique !"))


    @api.one
    @api.constrains('default_code')
    def _check_upper_default_code(self):
        if self.default_code:
            if self.default_code != self.default_code.upper():
                raise ValueError(_("The Reference must be upper !"))
            if self.default_code != self.default_code.strip():
                raise ValueError(_("The Reference must be without space !"))

    @api.one
    @api.constrains('name')
    def _check_upper_name(self):
        if self.name:
            if self.name != self.name.strip():
                raise ValueError(_("The name must be without space !"))

    # old api
    def copy(self, cr, uid, id, default=None, context=None):
        if default is None:
            default = {}
        template = self.browse(cr, uid, id, context=context)
        default['name'] = _("%s (copy)") % (template['name'])
        default['default_code'] = _("%s (COPY)") % (template['default_code'],)
        return super(product_template, self).copy(cr, uid, id, default=default, context=context)
      
    _defaults = {
        'type': 'product',
        
    }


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
                    # search the uom_id
                    uom_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                           'search_read',
                                                           [[['name', '=', self.uom_id.name],['active', '=', True]]], {
                                                               'fields': ['display_name', 'name', 'rounding', 'uom_type',
                                                                          'factor', 'active', 'category_id'],
                                                               'limit': 1})


                    # search the uom_po_ids
                    uom_po_ids = target_connection.execute_kw(db_target, uid_target, password_target, 'product.uom',
                                                              'search_read',
                                                              [[['name', '=', self.uom_po_id.name]]], {
                                                                  'fields': ['display_name', 'name', 'rounding', 'uom_type',
                                                                             'factor', 'active', 'category_id'],
                                                                  'limit': 1})

                    # search the product and update or create if not exist
                    products = target_connection.execute_kw(db_target, uid_target, password_target, 'product.template',
                                                            'search_read',
                                                            [[['default_code', '=', self.default_code],['active', '=', True]]],
                                                            {'fields': ['default_code', 'baracode_cmc', ],
                                                             'limit': 1})

                  
                    if uom_po_ids and uom_ids and categ_ids:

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
                    elif not uom_po_ids and not uom_ids and not categ_ids:
                        message = message + _(" Verify the product unit and the product category") + _("\n")

                    else:
                        message = message + str(srv)+ _(" : Pas de connexion") + _("\n")


                except Exception, e:
                    message = message + (_("%s") % e)
                    raise Warning(_("Unable to create product. 'Error: %s'") % e)

            except Exception, e1:
                message = message + (_("%s") % e1)
                logger.exception("Fatal error in main loop")
            finally:
                message = message

        raise osv.except_osv(_('Alert!'), _(
                '%s .' % (message)))


    #old api
    def name_get(self, cr, user, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if not len(ids):
            return []

        def _name_get(d):
            name = d.get('name', '')
            code = context.get('display_default_code', True) and d.get('default_code', False) or False
            if code:
                name = '[%s] %s ' % (code, name)
            return (d['id'], name)

        # all user don't have access to seller and partner
        # check access and use superuser
        self.check_access_rights(cr, user, "read")
        self.check_access_rule(cr, user, ids, "read", context=context)

        result = []
        for product in self.browse(cr, user, ids, context=context):
            variant = ''
            name = variant and "%s (%s)" % (product.name, variant) or product.name
            mydict = {
                'id': product.id,
                'name': name,
                'default_code': product.default_code,
            }
            result.append(_name_get(mydict))

        return result


