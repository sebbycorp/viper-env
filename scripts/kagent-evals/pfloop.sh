while true; do kubectl --context maniak-omni-viper -n kagent port-forward deploy/kagent-controller 28085:8085 28083:8083 28556:5556 >>"$1/pf.log" 2>&1; sleep 3; done
