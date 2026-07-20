import { View, Text, StyleSheet } from "react-native";

export default function HomeScreen() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>EvidenceEU</Text>
      <Text style={styles.subtitle}>Mobile app coming soon</Text>
      <Text style={styles.version}>v0.1.0 (scaffold)</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#faf9f8",
  },
  title: {
    fontSize: 32,
    fontWeight: "700",
    color: "#005796",
    marginBottom: 8,
  },
  subtitle: {
    fontSize: 18,
    color: "#414751",
    marginBottom: 16,
  },
  version: {
    fontSize: 14,
    color: "#717782",
  },
});
