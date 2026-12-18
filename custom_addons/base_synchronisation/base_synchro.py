# -*- coding: utf-8 -*-
##############################################################################
# For copyright and license notices, see __openerp__.py file in module root
# directory
##############################################################################

from openerp import models, fields, api, _
from openerp.exceptions import Warning
import logging
_logger = logging.getLogger(__name__)
import xmlrpclib
import ssl
from openerp.osv import expression,osv
from openerp.tools.safe_eval import safe_eval as eval
from openerp.exceptions import except_orm, Warning, RedirectWarning
from datetime import date, datetime

class manager(models.Model):
    """"""

    _name = 'base.manager'
    _description = 'Base Synchro'

    name = fields.Char(
        string='Name',
        required=True
        )

    source_host = fields.Char(
        string='Source Hostname',
        required=True,
        default='http://localhost:8069',
        )
    source_database = fields.Char(
        string='Source Database',
        required=True
        )
    source_login = fields.Char(
        string='Source Login',
        required=True
        )
    source_password = fields.Char(
        string='Source Password',
        required=True
        )

    target_host = fields.Char(
        string='Target Hostname',
        required=True,
        default='https://196.245.358.23',
        )
    target_database = fields.Char(
        string='Target Database',
        required=True
        )
    target_login = fields.Char(
        string='Target Login',
        required=True
        )
    target_password = fields.Char(
        string='Target Password',
        required=True
        )
    action_ids = fields.One2many(
        'base.action',
        'manager_id',
        string='Actions',
        copy=False,
        )

    start_write_date = fields.Datetime('Start write date')
    end_write_date = fields.Datetime('End write date', default=datetime.now())


    @api.multi
    def open_connections(self):

        username_source = self.source_login
        password_source = self.source_password
        db_source = self.source_database
        host_source = self.source_host

        username_target = self.target_login
        password_target = self.target_password
        db_target = self.target_database
        host_target = self.target_host

        try:
            _logger.info('Getting source connection')
            url1_source = '%s/xmlrpc/2/common'%host_source
            url2_source = '%s/xmlrpc/2/object'%host_source
            if('https' in host_source):
                ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                common_source = xmlrpclib.ServerProxy(url1_source, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
                uid_source = common_source.authenticate(db_source, username_source, password_source, {})
                source_connection = xmlrpclib.ServerProxy(url2_source, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
            else:
                common_source = xmlrpclib.ServerProxy(url1_source)
                uid_source = common_source.authenticate(db_source, username_source, password_source, {})
                source_connection = xmlrpclib.ServerProxy(url2_source)
        except Exception, e:
            raise Warning(_("Unable to Connect to Database. 'Error: %s'") % e)
        try:
            _logger.info('Getting target connection')
            url1_target = '%s/xmlrpc/2/common'%host_target
            url2_target = '%s/xmlrpc/2/object'%host_target
            if('https' in host_target):
                ssl.PROTOCOL_SSLv23 = ssl.PROTOCOL_TLSv1
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False, context=ssl._create_unverified_context())
            else:
                common_target = xmlrpclib.ServerProxy(url1_target, verbose=False, use_datetime=False)
                uid_target = common_target.authenticate(db_target, username_target, password_target, {})
                target_connection = xmlrpclib.ServerProxy(url2_target, verbose=False, use_datetime=False)

        except Exception, e:
            raise Warning( _("Unable to Connect to Database. 'Error: %s'") % e)

        return [source_connection,uid_source, target_connection,uid_target]



    @api.one
    def run_actions_manual(self):
        '''Run all actions (none repeating)'''
        (source_connection,uid_source, target_connection, uid_target) = self.open_connections()
        messages=""
        next_start_write_date = self.start_write_date
        for action in self.action_ids:
            if(action.action_active):
                res = action.run_action(source_connection,uid_source, target_connection, uid_target)
                if res[0]['message'] != '':
                    messages += "\n" + str(res[0]['message'])
                next_start_write_date = res[0]['next_start_write_date']

        messages += "\n" + "Next start date: " + datetime.strptime(next_start_write_date, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y  %H:%M:%S')

        raise Warning(_("Results : %s") % messages)


    def run_actions(self, cr, user, context={}):
        '''Run all actions (none repeating)'''
        conf_ids= self.search(cr, user, [])
        confs = self.browse(cr,user,conf_ids)
        for rec in confs:
            _logger.info(rec.name)
            messages = ""
            next_start_write_date = rec.start_write_date
            with_errors = False
            try:
                (source_connection,uid_source, target_connection, uid_target) = rec.open_connections()
                for action in rec.action_ids:
                    if(action.action_active):
                        res = action.run_action(source_connection,uid_source, target_connection, uid_target)
                        if res[0]['message'] != '':
                            messages += "\n" + str(res[0]['message'])

                        if res[0]['with_errors'] == True:
                            with_errors = True

                        next_start_write_date = res[0]['next_start_write_date']

                messages += "\n" + "Next start date: " + datetime.strptime(next_start_write_date, '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y  %H:%M:%S')
            except Exception, e:
                pass
                messages += str(e) + "\n"
                with_errors = True

            parameter_obj = self.pool.get('ir.config_parameter')
            synchro_alert_email_to = parameter_obj.get_param(cr, user, 'synchro_alert_email_to')
            if with_errors == True and synchro_alert_email_to:
                ir_mail_server = self.pool.get('ir.mail_server')
                object = _("[Errors] ") + rec.name
                message = messages
                msg = ir_mail_server.build_email("noreply@cmctunisia.com", [synchro_alert_email_to], object, message)
                ir_mail_server.send_email(cr, user, msg)

            #change the date of next update
            rec.write({'start_write_date': next_start_write_date})
            _logger.info(_("Results : %s"), messages)





class action(models.Model):

    _name = 'base.action'
    _description = 'action'
    _order = 'sequence'

    sequence = fields.Integer(
        string='Sequence'
        )
    name = fields.Char(
        string='Name',
        required=True
        )
    manager_id = fields.Many2one(
        'base.manager',
        string='Manager',
        required=True
        )
    action_model = fields.Many2one( 'ir.model',
        string='Model',
        required=True,
        help="the name of the model to update"
        )
    action_model_name = fields.Char(
        related='action_model.model',
        readonly=True,
        string='Model Name',
        )
    action_fields_ids = fields.One2many(
        'base.fields',
        'action_id',
        string='Fields',
        copy=False,
        )
    action_key_fields = fields.Char(
        string='Fields Candidate Keys',
        required=True,
        help="list of CK for the model to update",

        )
    action_active= fields.Boolean(
        string="Active"
    )
    note = fields.Text(
        string='Notes',
        help='Add Notes'
        )
    additional_domain = fields.Char(
        string='Additional Domain',
        )

    @api.multi
    def onchange_action_model(self, action_fields_ids=False, action_model=False, context=None):

        if context is None:
            context = {}
        res = {'value': {'action_fields_ids': []}}
        if(action_model):
            for model in self.env['ir.model'].browse(action_model):
                for model_field in model.field_id:
                    rs = {
                         'ir_field_id':model_field,
                    }
                    res['value']['action_fields_ids'].append(rs)

        return res

    @api.one
    def run_action( self, source_connection=False, uid_source=False, target_connection=False, uid_target=False):
        password_source = self.manager_id.source_password
        db_source = self.manager_id.source_database

        password_target = self.manager_id.target_password
        db_target = self.manager_id.target_database

        #prepare list of simple fields
        action_simple_fields = "["
        action_simple_fields_ids=self.env['base.fields'].search([('action_id','=',self.id),('ttype','!=','many2one'),('to_import','=',True)])
        for action_field in action_simple_fields_ids:
            action_simple_fields += "'"+action_field.name+"',"
        action_simple_fields += "'write_date',"
        action_simple_fields += "]"

        i = 0
        d = 0
        k = 0
        j = 0
        error = ''
        messageContent = ''
        next_start_write_date = self.manager_id.start_write_date

        #read simple field no foreign
        if self.additional_domain:
            action_domain = "['write_date', '>=', '" + self.manager_id.start_write_date + "']"

            if self.manager_id.end_write_date:
                action_domain += ", ['write_date', '<=', '" + self.manager_id.end_write_date + "']"

            action_domain += ", " + self.additional_domain

            action_domain = str(expression.normalize_domain(expression.normalize_leaf(eval(action_domain))))
            source_list_obj = source_connection.execute_kw(db_source, uid_source, password_source, self.action_model_name, 'search_read', [expression.normalize_leaf(eval(action_domain))], {'fields': expression.normalize_leaf(eval(action_simple_fields)), 'order': 'write_date'})
        else:
            domain = [['write_date','>=',self.manager_id.start_write_date],['write_date','<=',self.manager_id.end_write_date]] if self.manager_id.end_write_date else [['write_date','>=',self.manager_id.start_write_date]]
            source_list_obj=source_connection.execute_kw(db_source, uid_source, password_source, self.action_model_name, 'search_read', [domain] ,{'fields':expression.normalize_leaf(eval(action_simple_fields)), 'order' : 'write_date'})

        for obj in source_list_obj:
            foreign_field_error = False
            #prepare list of foreign fields
            action_foreign_fields_ids=self.env['base.fields'].search([('action_id','=',self.id),('ttype','=','many2one'),('to_import','=',True)])
            for action_field in action_foreign_fields_ids:
                action_foreign_fields = "['"+action_field.name+"']"
                #read foreign field and search equivalent in target database
                foreign_objs=source_connection.execute_kw(db_source, uid_source, password_source, self.action_model_name, 'search_read', [[['id','=',obj['id']]]] ,{'fields':expression.normalize_leaf(eval(action_foreign_fields))})
                if foreign_objs:
                    #normalize foreign candidate key
                    action_key_fields = "["
                    for key_field in action_field.foreign_key_fields.split(','):
                        action_key_fields += "'"+key_field+"',"
                    action_key_fields += "]"
                    #read candidate key value in source
                    if (foreign_objs[0][action_field.name]):
                        read_foreign_objs=source_connection.execute_kw(db_source, uid_source, password_source, action_field.relation, 'search_read', [[['id','=',foreign_objs[0][action_field.name][0]]]] ,{'fields':expression.normalize_leaf(eval(action_key_fields))})
                        if read_foreign_objs:
                            action_domain=''
                            for key in action_field.foreign_key_fields.split(','):
                                action_domain += str([expression.normalize_leaf(eval("'"+key+"'")),'=',read_foreign_objs[0][expression.normalize_leaf(eval("'"+key+"'"))]])+','

                            action_domain = str(expression.normalize_domain(expression.normalize_leaf(eval(action_domain))))

                            #search targed foreign by candidate key
                            target_foreign_list_obj=target_connection.execute_kw(db_target, uid_target, password_target, action_field.relation, 'search',  [expression.normalize_leaf(eval(action_domain))])
                            #add foreign field with equivalent value to the object to update
                            if(target_foreign_list_obj):
                                obj[str(action_field.name)] = target_foreign_list_obj[0]
                            else:
                                if 'name' in obj:
                                    obj_error_name = obj['name']
                                elif 'display_name' in obj:
                                    obj_error_name = obj['display_name']
                                else:
                                    obj_error_name = 'id: '.obj['id']

                                error += "[" + obj_error_name + "] Foreign field '" + action_field.name + "' not found on the target base: " + str(action_domain) + "\n"
                                foreign_field_error = True
                                j += 1
                                break;

            if foreign_field_error == False:
                action_domain=''
                for key in self.action_key_fields.split(','):
                    action_domain += str([expression.normalize_leaf(eval("'"+key+"'")),'=',obj[expression.normalize_leaf(eval("'"+key+"'"))]])+','

                action_domain = str(expression.normalize_domain(expression.normalize_leaf(eval(action_domain))))

                target_list_obj=target_connection.execute_kw(db_target, uid_target, password_target, self.action_model_name, 'search',  [expression.normalize_leaf(eval(action_domain))])
                if(target_list_obj):
                    try:
                        update_target_list_obj=target_connection.execute_kw(db_target, uid_target, password_target, self.action_model_name, 'write', [target_list_obj,obj] )
                        i += 1
                        d += 1
                        if error == '':
                            next_start_write_date = obj['write_date']
                    except Exception, e:
                        pass
                        j += 1
                        error += str(e) + str(action_domain) + "\n"
                else:
                    try:
                        update_target_list_obj=target_connection.execute_kw(db_target, uid_target, password_target, self.action_model_name, 'create', [obj] )
                        i += 1
                        k += 1
                        if error == '':
                            next_start_write_date = obj['write_date']
                    except Exception, e:
                        pass
                        j += 1
                        error += str(e) + str(action_domain) + "\n"

        #return message
        if i > 0 or error != '':
            messageContent = _("Action: ") + str(self.name) + _(" => Creation ") + str(k) + _(" record(s) | Update ") + str(d) + _(" record(s)")
            if error != '':
                messageContent += " | " + str(j) + _(" Error(s): ") + str(error)

        res = {}
        res['next_start_write_date'] = next_start_write_date
        res['message'] = messageContent
        res['with_errors'] = True if error != '' else False
        return res



    class fields(models.Model):

        _name = 'base.fields'
        _description = 'fields'
        _order ='to_import desc'


        ir_field_id = fields.Many2one('ir.model.fields',
        string='Model Fields',
        readonly=True,

        )

        name = fields.Char(
        related='ir_field_id.name',
        readonly=True,
        string='Field Name',
        )
        ttype = fields.Selection(
        related='ir_field_id.ttype',
        readonly=True,
        string='Field Type',
        )
        relation = fields.Char(
        related='ir_field_id.relation',
        readonly=True,
        string='Object Relation',
        )

        to_import = fields.Boolean(
        string='Import Field',
        help="Check to import field only if type != one2many or many2many you have to add an action for them"
        )
        foreign_key_fields = fields.Char(
        string='Foreign Candidate Keys',
        help="required if type= many2one"

        )
        action_id = fields.Many2one(
        'base.action',
        string='Action',
        required=True
        )


