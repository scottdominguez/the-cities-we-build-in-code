package city.routes
import rego.v1
default allow := false
allow if {
    input.role == "tester"
    input.version == 2
    input.environment == "sandbox"
    input.synthetic == true
    input.action == "exercise"
}
