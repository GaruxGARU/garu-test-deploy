class WorkOrder {
  final int id;
  final String title;
  final String site;
  final String description;
  final String priority;
  final String status;

  const WorkOrder({required this.id, required this.title, required this.site,
    required this.description, required this.priority, required this.status});

  factory WorkOrder.fromJson(Map<String, dynamic> map) => WorkOrder(
    id: map['id'] as int,
    title: map['title'] as String,
    site: map['site'] as String,
    description: map['description'] as String,
    priority: map['priority'] as String,
    status: map['status'] as String,
  );
}

class PendingAction {
  final int orderId;
  final String status;

  const PendingAction({required this.orderId, required this.status});
  factory PendingAction.fromJson(Map<String, dynamic> map) => PendingAction(
    orderId: map['order_id'] as int, status: map['status'] as String);
  Map<String, dynamic> toJson() => {'order_id': orderId, 'status': status};
}
