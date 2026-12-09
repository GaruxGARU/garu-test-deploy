import 'package:flutter_test/flutter_test.dart';
import 'package:fieldops_mobile/work_order_logic.dart';

void main() {
  test('work orders follow allowed lifecycle', () {
    expect(nextWorkOrderStatus('Open'), 'In Progress');
    expect(nextWorkOrderStatus('In Progress'), 'Resolved');
    expect(nextWorkOrderStatus('Resolved'), isNull);
  });
  test('priority labels preserve severity', () {
    expect(priorityLabel('High'), 'High priority');
  });
}
