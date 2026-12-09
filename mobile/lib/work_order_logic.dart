String? nextWorkOrderStatus(String status) {
  switch (status) {
    case 'Open': return 'In Progress';
    case 'In Progress': return 'Resolved';
    default: return null;
  }
}

String priorityLabel(String priority) {
  return '$priority priority';
}
