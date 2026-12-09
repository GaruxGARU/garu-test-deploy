import 'dart:async';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'api_client.dart';
import 'models.dart';
import 'work_order_logic.dart';

const String apiBase = String.fromEnvironment('API_BASE_URL', defaultValue: 'http://10.0.2.2:8000');
const Color navy = Color(0xFF142A3F);
const Color teal = Color(0xFF127E7B);

void main() => runApp(const FieldOpsApp());

class FieldOpsApp extends StatelessWidget {
  const FieldOpsApp({super.key});
  @override Widget build(BuildContext context) => MaterialApp(
    title: 'NetGeo FieldOps Training', debugShowCheckedModeBanner: false,
    theme: ThemeData(useMaterial3: true, colorScheme: ColorScheme.fromSeed(seedColor: teal),
      scaffoldBackgroundColor: const Color(0xFFF3F6F9), fontFamily: 'Roboto',
      appBarTheme: const AppBarTheme(backgroundColor: navy, foregroundColor: Colors.white)),
    home: const FieldOpsHome(),
  );
}

class FieldOpsHome extends StatefulWidget {
  const FieldOpsHome({super.key});
  @override State<FieldOpsHome> createState() => _FieldOpsHomeState();
}

class _FieldOpsHomeState extends State<FieldOpsHome> {
  final FieldApi api = FieldApi(apiBase);
  final TextEditingController username = TextEditingController(text: 'tech.amin');
  final TextEditingController password = TextEditingController();
  final List<PendingAction> queue = [];
  List<WorkOrder> orders = [];
  String? signedInAs;
  String? error;
  bool busy = false;

  @override void initState(){super.initState();_loadQueue();}
  @override void dispose(){username.dispose();password.dispose();super.dispose();}

  Future<void> _loadQueue() async {
    final prefs = await SharedPreferences.getInstance();
    final encoded = prefs.getString('training_pending_statuses') ?? '[]';
    try {
      final decoded = jsonDecode(encoded) as List<dynamic>;
      if(!mounted)return;
      setState((){queue.addAll(decoded.map((x)=>PendingAction.fromJson(x as Map<String,dynamic>)));});
    } catch (_) { /* ignore invalid training queue data */ }
  }

  Future<void> _saveQueue() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('training_pending_statuses',jsonEncode(queue.map((x)=>x.toJson()).toList()));
  }

  void _snack(String value){if(mounted) ScaffoldMessenger.of(context).showSnackBar(SnackBar(content:Text(value)));}

  Future<void> _login() async {
    setState((){busy=true;error=null;});
    try {
      final user = await api.login(username.text.trim(),password.text);
      password.clear();
      if(!mounted)return;
      setState((){signedInAs=user;});
      await _refresh();
    } catch(e){if(mounted)setState((){error=e.toString();});}
    finally{if(mounted)setState((){busy=false;});}
  }

  Future<void> _refresh() async {
    setState((){busy=true;error=null;});
    try {
      final result = await api.workOrders();
      if(mounted)setState((){orders=result;});
    }catch(e){if(mounted)setState((){error=e.toString();});}
    finally{if(mounted)setState((){busy=false;});}
  }

  Future<void> _update(WorkOrder order) async {
    final target = nextWorkOrderStatus(order.status);
    if(target==null)return;
    setState((){busy=true;});
    try {
      await api.updateStatus(order.id,target);
      _snack('Order #${order.id} updated to $target');
      await _refresh();
    } catch(e){
      if(FieldApi.isNetworkFailure(e)){
        // Queue only connectivity failures, not permissions/conflicts (HTTP 4xx).
        queue.add(PendingAction(orderId:order.id,status:target));
        await _saveQueue();
        if(mounted)setState((){});
        _snack('Offline: change queued. Sync after connection returns.');
      }else{_snack('Update rejected: $e');}
    }finally{if(mounted)setState((){busy=false;});}
  }

  Future<void> _syncQueue() async {
    if(queue.isEmpty){_snack('No pending changes');return;}
    setState((){busy=true;});
    int synced=0;
    try{
      while(queue.isNotEmpty){
        final action=queue.first;
        await api.updateStatus(action.orderId,action.status);
        queue.removeAt(0);synced++;
        await _saveQueue();
      }
      _snack('$synced offline changes synchronized');
      await _refresh();
    }catch(e){_snack('$synced synced; remaining ${queue.length}. Check: $e');}
    finally{if(mounted)setState((){busy=false;});}
  }

  Future<void> _incidentDialog(WorkOrder order) async {
    final message=TextEditingController();String severity='Medium';
    final submitted=await showDialog<bool>(context:context,builder:(ctx)=>StatefulBuilder(builder:(ctx,setLocal)=>AlertDialog(
      title:Text('Incident · Order #${order.id}'),
      content:Column(mainAxisSize:MainAxisSize.min,children:[
        DropdownButtonFormField<String>(initialValue:severity,decoration:const InputDecoration(labelText:'Severity'),
          items:['Low','Medium','High'].map((v)=>DropdownMenuItem(value:v,child:Text(v))).toList(),onChanged:(v)=>setLocal(()=>severity=v??'Medium')),
        TextField(controller:message,maxLines:3,decoration:const InputDecoration(labelText:'What happened?')),
      ]),
      actions:[TextButton(onPressed:()=>Navigator.pop(ctx,false),child:const Text('Cancel')),
        FilledButton(onPressed:()=>Navigator.pop(ctx,true),child:const Text('Submit'))],
    )));
    if(submitted==true){
      try{await api.reportIncident(order.id,severity,message.text);_snack('Incident submitted');}
      catch(e){_snack('Incident failed: $e');}
    }
    message.dispose();
  }

  @override Widget build(BuildContext context){
    return Scaffold(
      appBar:AppBar(title:const Text('FIELDOPS  /  Training'),actions:[
        if(signedInAs!=null)IconButton(tooltip:'Sign out',onPressed:(){setState((){signedInAs=null;api.token=null;orders=[];});},icon:const Icon(Icons.logout)),
      ]),
      body:signedInAs==null?_loginBody():_dashboardBody(),
    );
  }

  Widget _loginBody(){return Center(child:SingleChildScrollView(padding:const EdgeInsets.all(22),child:ConstrainedBox(constraints:const BoxConstraints(maxWidth:400),child:Card(child:Padding(padding:const EdgeInsets.all(24),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
    const Icon(Icons.engineering_outlined,size:42,color:teal),const SizedBox(height:18),
    Text('Field technician sign in',style:Theme.of(context).textTheme.headlineSmall?.copyWith(fontWeight:FontWeight.bold)),
    const SizedBox(height:8),const Text('Only synthetic training accounts. Never use customer credentials.'),
    const SizedBox(height:24),TextField(controller:username,decoration:const InputDecoration(labelText:'Username',border:OutlineInputBorder())),
    const SizedBox(height:14),TextField(controller:password,obscureText:true,decoration:const InputDecoration(labelText:'Password',border:OutlineInputBorder())),
    if(error!=null)Padding(padding:const EdgeInsets.only(top:12),child:Text(error!,style:const TextStyle(color:Colors.red))),
    const SizedBox(height:22),SizedBox(width:double.infinity,child:FilledButton(onPressed:busy?null:_login,child:Text(busy?'Connecting...':'Sign in'))),
    const SizedBox(height:12),Text('API: $apiBase',style:const TextStyle(fontSize:11,color:Colors.blueGrey)),
  ]))))));}

  Widget _dashboardBody(){return RefreshIndicator(onRefresh:_refresh,child:ListView(padding:const EdgeInsets.all(16),children:[
    Card(color:navy,child:Padding(padding:const EdgeInsets.all(18),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
      Text('Welcome, $signedInAs',style:const TextStyle(color:Colors.white,fontWeight:FontWeight.w700,fontSize:20)),
      const SizedBox(height:8),const Text('Assigned work orders · Field operations training',style:TextStyle(color:Color(0xFFB6CFD5))),
      const SizedBox(height:14),Wrap(spacing:8,runSpacing:8,children:[
        Chip(label:Text('${orders.length} assigned')),
        ActionChip(label:Text('${queue.length} pending offline'),onPressed:busy?null:_syncQueue),
      ])
    ]))),
    if(error!=null)Padding(padding:const EdgeInsets.all(8),child:Text(error!,style:const TextStyle(color:Colors.red))),
    const SizedBox(height:12),
    if(busy)const LinearProgressIndicator(),
    for(final order in orders)Card(margin:const EdgeInsets.symmetric(vertical:6),child:Padding(padding:const EdgeInsets.all(15),child:Column(crossAxisAlignment:CrossAxisAlignment.start,children:[
      Row(children:[Expanded(child:Text('#${order.id}  ${order.title}',style:const TextStyle(fontWeight:FontWeight.bold,fontSize:15))),
        Chip(label:Text(order.priority),padding:EdgeInsets.zero)]),
      const SizedBox(height:4),Text(order.site,style:const TextStyle(color:Colors.blueGrey)),
      const SizedBox(height:6),Text(order.description),
      const SizedBox(height:10),Wrap(spacing:8,children:[
        Chip(label:Text(order.status),backgroundColor:const Color(0xFFE5F3F0)),
        if(nextWorkOrderStatus(order.status)!=null)OutlinedButton(onPressed:busy?null:()=>_update(order),child:Text('Mark ${nextWorkOrderStatus(order.status)}')),
        TextButton.icon(onPressed:()=>_incidentDialog(order),icon:const Icon(Icons.report_outlined),label:const Text('Report incident')),
      ])
    ]))),
    if(orders.isEmpty&&!busy)const Padding(padding:EdgeInsets.all(36),child:Center(child:Text('No assigned work orders.'))),
    const SizedBox(height:16),const Text('TRAINING LAB · Offline status changes require manual sync. Conflicting or unauthorized changes are not retried automatically.',textAlign:TextAlign.center,style:TextStyle(fontSize:11,color:Colors.blueGrey)),
  ]));}
}
